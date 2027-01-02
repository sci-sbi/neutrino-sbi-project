"""Build the website of the lecture in ``_site/``.

Run it from any folder::

    python -m pip install -r site/requirements.txt
    python site/build.py

The website has three parts: the front page, the practice as it is, and the project. The background pages of the project
are converted from ``project/docs/*.md``, with the formulas in MathML. It stops if a link or a picture is missing.

``NAME`` is the only place that decides the name of the repository and the address of the website. The notebooks and the
READMEs hold the same name, because they are read without this script. This command changes it everywhere::

    python site/build.py --rename new-name
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from typing import NamedTuple
from urllib.parse import unquote

import pypandoc
from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image

OWNER, NAME = "sci-sbi", "ai-hep-school-2026"
REPOSITORY = f"{OWNER}/{NAME}"
ADDRESS = f"https://{OWNER}.github.io/{NAME}/"
COLAB = f"https://colab.research.google.com/github/{REPOSITORY}/blob/main/project/notebooks/"

ROOT = Path(__file__).resolve().parents[1]
SITE, PAGES, PROJECT, PRACTICE = ROOT / "_site", ROOT / "site" / "pages", ROOT / "project", ROOT / "practice"
LAYOUT = Template((PAGES / "layout.html").read_text(encoding="utf-8"))


class Page(NamedTuple):
    """One page of the project."""

    name: str  # of the HTML file
    label: str  # in the navigation
    source: str  # Markdown
    description: str


class Notebook(NamedTuple):
    """One notebook of the project."""

    name: str
    time: str
    task: str
    reading: tuple[str, ...]  # names of pages


NOTEBOOKS = [
    Notebook(
        "0a_detector",
        "1 hour",
        "You study the response of the detector from the center to the edge, and the energy spectrum.",
        ("detector",),
    ),
    Notebook(
        "0b_npe",
        "2 hours",
        "You train a network for three small simulators: an event in a detector, a gravitational wave, and a magnet.",
        ("sbi", "machine_learning"),
    ),
    Notebook(
        "1_reconstruction",
        "3.5 hours",
        "You reconstruct the energy and the vertex of single events with a classical fit and with NPE, and compare "
        "their precision from the center to the edge.",
        ("statistics",),
    ),
    Notebook(
        "2_reliability",
        "2 hours",
        "You test the coverage of the posteriors, and tune the simulation with calibration data.",
        (),
    ),
    Notebook(
        "3_oscillation",
        "4 hours",
        "You measure the two oscillation parameters with three analyses, and compare their precision and bias.",
        (),
    ),
]


# ------------------------------------------------------------------------------------------------- Markdown to HTML
def mathml(text: str) -> str:
    """Put a thin space around the names of functions, as TeX does. The browsers leave it out."""
    name = r'<mi mathvariant="normal">(?:cos|ln|log|sin)</mi>'
    name = rf"(?:<mrow>{name}<mo>&#8289;</mo></mrow>|{name}(?!<mo>&#8289;))"
    space = '<mspace width="0.167em"></mspace>'
    text = re.sub(rf"(?<!−)(</m[in]>)(?={name})", rf"\1{space}", text)
    text = re.sub(rf"(<msup>{name}<mn>\d+</mn></msup>)", rf"\1{space}", text)
    return re.sub(rf"(?<!<msup>)({name})(?!(<mrow>)?<mo[^>]*prefix)", rf"\1{space}", text)


def figure(match: re.Match[str]) -> str:
    """Return a picture with its caption, and with its size, so that the text does not move while it loads."""
    source, alt, caption = match["source"], match["alt"], match["caption"]
    with Image.open(PROJECT / "docs" / source) as picture:
        width, height = picture.size
    if source.endswith(".gif"):
        shown = video(source, width, height, alt)
    else:
        shown = f'<img src="{source}" width="{width}" height="{height}" loading="lazy" alt="{alt}">'
    return f"<figure>{shown}<figcaption>{caption}</figcaption></figure>"


def video(source: str, width: int, height: int, alt: str) -> str:
    """Return an animation as a video. It has less data than the GIF and does not stop while it loads."""
    name = source.removesuffix(".gif")
    return (
        f'<video src="{name}.mp4" poster="{name}.webp" width="{width}" height="{height}" aria-label="{alt}" '
        "autoplay loop muted playsinline></video>"
    )


def convert_animation(path: Path, width: int = 1140) -> None:
    """Replace a GIF of the website by a video and by its first picture, which is there until the video has loaded."""
    with Image.open(path) as picture:
        size = min(width, picture.width), round(picture.height * min(width, picture.width) / picture.width)
        picture.convert("RGB").resize(size, Image.Resampling.LANCZOS).save(path.with_suffix(".webp"), quality=72)
    options = ["-vf", f"scale={size[0] // 2 * 2}:{size[1] // 2 * 2}:flags=lanczos", "-c:v", "libx264"]
    options += [
        "-preset",
        "slow",
        "-tune",
        "animation",
        "-crf",
        "29",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-an",
    ]
    command = [get_ffmpeg_exe(), "-v", "error", "-y", "-i", path, *options]
    subprocess.run([*command, path.with_suffix(".mp4")], check=True)
    path.unlink()


PICTURE = re.compile(
    r'<p align="center">\s*<img src="(?P<source>[^"]+)" width="\d+" alt="(?P<alt>[^"]*)">\s*<br>\s*'
    r"<em>(?P<caption>.*?)</em>\s*</p>",
    re.DOTALL,
)


def site_link(match: re.Match[str]) -> str:
    """Turn a link between the files of the repository into a link between the pages."""
    target = match[1]
    if notebook := re.fullmatch(r"\.\./notebooks/(\w+)\.ipynb", target):
        target = f"notebooks.html#{notebook[1]}"
    elif page := re.fullmatch(r"(\w+)\.md(#.*)?", target):
        target = ("start" if page[1] == "install" else page[1]) + ".html" + (page[2] or "")
    return f'href="{target}"'


def convert(text: str) -> str:
    """Convert the Markdown of GitHub to HTML."""
    text = re.sub(r"\{\\rm\s+([^{}]+)\}", r"{\\mathrm{\1}}", text)  # pandoc does not know \rm
    options = ["--mathml", "--wrap=none", "--syntax-highlighting=none", "--fail-if-warnings"]
    text = PICTURE.sub(figure, pypandoc.convert_text(text, "html5", format="gfm", extra_args=options))
    text = re.sub(r'<p>(<math display="block".*?</math>)</p>', r'<div class="formula">\1</div>', text, flags=re.DOTALL)
    text = re.sub(r"<table>.*?</table>", r'<div class="wide">\g<0></div>', text, flags=re.DOTALL)
    return re.sub(r'href="([^"]+)"', site_link, mathml(text))


# ------------------------------------------------------------------------------------------------------------ pages
BACKGROUND = {
    "detector": ("Detector", "How light propagates in the detector, and how oscillation changes the energy spectrum."),
    "sbi": ("SBI", "The principle of simulation-based inference, with examples from physics and beyond."),
    "machine_learning": ("Machine learning", "Neural networks, their training, and neural posterior estimation."),
    "statistics": ("Statistics", "Likelihood, posterior, coverage, and closure tests."),
    "reading": ("Reading", "One main reference for each topic of the project, and further literature."),
}


def project_pages() -> list[Page]:
    """Return the pages of the project in the order of the navigation."""

    def written(name: str) -> str:
        return (PAGES / f"{name}.md").read_text(encoding="utf-8")

    def docs(name: str) -> str:
        return (PROJECT / "docs" / f"{name}.md").read_text(encoding="utf-8")

    installation = docs("install").replace("# Installation", "## Installation", 1)
    return [
        Page("index", "Overview", written("overview"), "A project on simulation-based inference for neutrino physics."),
        Page("start", "Start", written("start") + "\n" + installation, "Two ways to work on the project."),
        Page("notebooks", "Notebooks", written("notebooks"), "The five notebooks of the project."),
        *(Page(name, label, docs(name), description) for name, (label, description) in BACKGROUND.items()),
    ]


def title_of(text: str) -> str:
    """Return the first heading of a Markdown text."""
    return re.findall(r"^# (.+)$", text, re.MULTILINE)[0]


def notebook_title(notebook: Notebook) -> str:
    content = json.loads((PROJECT / "notebooks" / f"{notebook.name}.ipynb").read_text(encoding="utf-8"))
    return title_of("".join(content["cells"][0]["source"]))


def table_of_notebooks() -> str:
    rows = "".join(
        f'<tr><td><a href="notebooks.html#{n.name}">{notebook_title(n)}</a></td><td>{n.task}</td>'
        f'<td class="time">{n.time}</td></tr>\n'
        for n in NOTEBOOKS
    )
    return f"<table>\n<tr><th>Notebook</th><th>What you do</th><th>Time</th></tr>\n{rows}</table>"


def list_of_notebooks() -> str:
    return "\n".join(card(notebook) for notebook in NOTEBOOKS)


def card(notebook: Notebook) -> str:
    """Return one notebook with its time, its task, the recommended reading, and the two buttons."""
    names = [f'<a href="{n}.html">{title_of((PROJECT / "docs" / f"{n}.md").read_text())}</a>' for n in notebook.reading]
    reading = f"<p>Read before: {', '.join(names)}</p>\n" if names else ""
    return (
        f'<section class="notebook" id="{notebook.name}">\n<span class="time">{notebook.time}</span>\n'
        f"<h2>{notebook_title(notebook)}</h2>\n<p>{notebook.task}</p>\n{reading}"
        f'<div class="buttons"><a class="button" href="{COLAB}{notebook.name}.ipynb">Open in Colab</a>\n'
        f'<a class="button second" href="notebooks/{notebook.name}.ipynb" download>Download</a></div>\n</section>'
    )


def navigation(pages: list[Page], current: Page) -> str:
    links = "\n".join(
        f'<a href="{page.name}.html"{" aria-current=page" if page is current else ""}>{page.label}</a>'
        for page in pages
    )
    return (
        '<p class="where"><a href="../index.html">Lecture</a> / Project</p>\n'
        f'<nav class="pages" aria-label="Pages of the project">\n{links}\n</nav>\n'
    )


def turn(pages: list[Page], current: Page) -> str:
    """Return the links to the previous and the next page."""
    i = pages.index(current)
    back = f'<a href="{pages[i - 1].name}.html">← {pages[i - 1].label}</a>' if i else ""
    forward = f'<a href="{pages[i + 1].name}.html">{pages[i + 1].label} →</a>' if i + 1 < len(pages) else ""
    return f'<nav class="turn" aria-label="Previous and next page">{back}{forward}</nav>'


def contents(body: str) -> str:
    """Return the sections of a long page as a list that opens on a click."""
    sections = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    items = "".join(f'<li><a href="#{name}">{title}</a></li>' for name, title in sections)
    return f'<details class="contents"><summary>On this page</summary><ul>{items}</ul></details>'


def write_page(path: str, title: str, description: str, body: str, card: str) -> None:
    """Write one page. ``path`` is relative to the front page, ``card`` is the picture for a link in a chat."""
    values = {
        "title": html.escape(title),
        "description": html.escape(description),
        "path": path.removesuffix("index.html"),
        "root": "../" * path.count("/"),
        "body": body,
        "address": ADDRESS,
        "repository": REPOSITORY,
        "card": card,
    }
    (SITE / path).write_text(LAYOUT.substitute(values), encoding="utf-8")


def write_project(page: Page, pages: list[Page]) -> None:
    """Convert one page of the project."""
    parts = {"{{repository}}": REPOSITORY, "{{colab}}": COLAB}
    parts |= {"{{table of notebooks}}": table_of_notebooks(), "{{list of notebooks}}": list_of_notebooks()}
    source = page.source
    for mark, value in parts.items():
        source = source.replace(mark, value)
    body = convert(source)
    if page.name in BACKGROUND:
        body = body.replace("</h1>", "</h1>\n" + contents(body), 1)
    title = title_of(page.source)
    text = f'{navigation(pages, page)}<div class="text">\n{body}\n</div>\n{turn(pages, page)}'
    write_page(f"project/{page.name}.html", title, page.description, text, "project")


# ----------------------------------------------------------------------------------------------------------- checks
class Links(HTMLParser):
    """The targets of the links and pictures of one page, and the names of its parts."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.targets: list[str] = []
        self.names: set[str] = set()
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if key in {"href", "src", "srcset", "poster"} and value:
                self.targets.append(value)
            elif key == "id" and value:
                self.names.add(value)


def missing_targets() -> list[str]:
    """Return every local link and picture of the website that leads nowhere."""
    pages = {path: Links(path) for path in SITE.rglob("*.html")}
    missing = []
    for path, links in pages.items():
        for target in links.targets:
            if re.match(r"[a-z]+:", target):
                continue
            file, _, name = unquote(re.sub(r"\?[^#]*", "", target)).partition("#")
            goal = (path.parent / file).resolve() if file else path
            if not goal.is_file() or (name and name not in pages[goal].names):
                missing.append(f"{path.relative_to(SITE)}: {target}")
    return missing


def version_style() -> None:
    """Add a version to the address of the style, so that no browser shows a new page with the old style."""
    version = hashlib.sha256((SITE / "style.css").read_bytes()).hexdigest()[:8]
    for path in SITE.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        if 'style.css"' in text:
            path.write_text(text.replace('style.css"', f'style.css?{version}"'), encoding="utf-8")


def tracked_texts() -> dict[Path, str]:
    """Return the text files of the repository."""
    names = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    texts = {}
    for path in (ROOT / name for name in names.split("\0") if name):
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # a picture or data
    return texts


def rename(new: str) -> None:
    """Change the name of the repository in every file."""
    for path, text in tracked_texts().items():
        if NAME in text:
            path.write_text(text.replace(NAME, new), encoding="utf-8", newline="\n")
            print(path.relative_to(ROOT))


# ------------------------------------------------------------------------------------------------------------ build
def build() -> None:
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(PROJECT / "docs" / "img", SITE / "project" / "img")
    (SITE / "img").mkdir()
    shutil.copy(PROJECT / "docs" / "img" / "photons.gif", SITE / "img")
    convert_animation(SITE / "img" / "photons.gif", width=640)  # it is small on the front page
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(convert_animation, sorted((SITE / "project" / "img").rglob("*.gif"))))
    shutil.copytree(PRACTICE, SITE / "practice", ignore=shutil.ignore_patterns("README.md", "__pycache__", ".*"))
    own = PRACTICE / "img" / "icon.svg", *(ROOT / "site" / "img").iterdir()
    for picture in (*own, *(PROJECT / "docs" / "img").glob("sci-sbi-*.svg")):
        shutil.copy(picture, SITE / "img")
    shutil.copy(ROOT / "site" / "style.css", SITE)
    (SITE / "project" / "notebooks").mkdir()
    for notebook in NOTEBOOKS:
        shutil.copy(PROJECT / "notebooks" / f"{notebook.name}.ipynb", SITE / "project" / "notebooks")

    front = (PAGES / "lecture.html").read_text(encoding="utf-8")
    description = "A lecture with a practice and a project, AI@HEP winter school, 4 January 2027."
    write_page("index.html", "Simulation-based inference for scientific applications", description, front, "lecture")
    pages = project_pages()
    for page in pages:
        write_project(page, pages)
    version_style()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the website of the lecture in _site/.")
    parser.add_argument("--rename", metavar="NAME", help="change the name of the repository in every file")
    new = parser.parse_args().rename
    if new:
        rename(new)
        return
    build()
    if problems := missing_targets():
        raise SystemExit("These targets do not exist:\n" + "\n".join(problems))
    print(f"{SITE}: {len(list(SITE.rglob('*.html')))} pages")


if __name__ == "__main__":
    main()
