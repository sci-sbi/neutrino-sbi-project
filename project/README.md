<a href="https://github.com/sci-sbi">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/sci-sbi-dark.svg">
    <img align="right" src="docs/img/sci-sbi-light.svg" alt="Sci-SBI" width="190">
  </picture>
</a>

# neutrino-sbi-project

[![Python 3.10 to 3.14](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

**From the light of a single event to neutrino oscillation**, with simulation-based inference (SBI). This project is the
homework of the lecture "Simulation-based inference for scientific applications" at the
[AI@HEP winter school](https://indico.ihep.ac.cn/event/31088/), 4 January 2027. You work at your own pace, alone or in a group.
The project takes about 14 hours.

**All pages of the project: [sci-sbi.github.io/ai-hep-school-2026/project](https://sci-sbi.github.io/ai-hep-school-2026/project/)**

Reactor neutrino experiments determine the parameters of neutrino oscillation from the energy spectrum of antineutrinos, which
is measured with large liquid scintillator detectors. For this purpose, the energy and the vertex of each event are
reconstructed from the light that reaches the photomultiplier tubes (PMTs). Near the edge of the detector, this reconstruction
is difficult, because a part of the light is trapped by total reflection and is not described by a simple likelihood. One way to
address this problem is neural posterior estimation (NPE), a method of SBI that learns the posterior of the energy and the
vertex from simulated events.

In this project, you carry out the main steps of such an analysis in a simulated, very simplified liquid scintillator detector,
inspired by the JUNO detector. The detector is two-dimensional, i.e., a disk of scintillator that is surrounded by water and 64
PMTs. The model and its simplifications are described in [docs/detector.md](docs/detector.md).

First, you reconstruct the energy and the vertex of single events with NPE. Then, you test whether the resulting posteriors are
reliable. Finally, you use them to measure two parameters of neutrino oscillation, $\sin^2 \theta_{12}$ and $\Delta m^2_{21}$.

<p align="center">
  <img src="docs/img/photons.gif" width="660" alt="Animation: 300 photons spread from a vertex near the edge of a circular detector. Some of them are scattered or absorbed, and others are reflected repeatedly along the edge. The photomultiplier tubes that detect photons turn from black to green">
  <br>
  <em>300 photons of an event near the edge of the detector, where each line is the path of one photon. A part of the light is
  trapped by total reflection at the water (green squares) and arrives late. The energy and the vertex of the event are
  reconstructed from the charges and the first hit times of the PMTs.</em>
</p>

## Simulation-based inference

The parameters of a model are usually inferred with the likelihood, i.e., the probability of the observed data for given
parameters. In many experiments, however, the data result from a long chain of random processes. Such a chain can be simulated
in detail, but its likelihood cannot be computed. **Simulation-based inference (SBI)** addresses this problem by learning the
likelihood or the posterior directly from simulations. For this purpose, a neural network is trained on simulated data with
known parameters. The trained network is then applied to the measured data and provides the parameters together with their
uncertainties. A detailed introduction is given in [docs/sbi.md](docs/sbi.md).

Since SBI requires only a simulator, it is used in many scientific domains, from neutrino physics, gravitational waves, collider
physics, and cosmology to neuroscience, epidemiology, and climate science. This project is one example of many. The following
examples from physics are based on public data and published results, except for the last one, which is the subject of this
project. Click on a question to switch between them.

<details name="sbi" open>
<summary><b>From which direction did this neutrino come?</b></summary>
<p align="center">
  <img src="docs/img/sbi/sky.png" width="760" alt="Left: map of the sky with 25 dots, one of them marked by a circle. Right: elongated probability region of this event">
  <br>
  <em>Left: directions of 25 neutrino candidates for which IceCube issued alerts in 2026. Right:
  <a href="https://roc-2.icecube.wisc.edu/public/alerts/">public probability map</a> of the event marked by the circle. With
  <a href="https://arxiv.org/abs/2604.19846">NPE</a>, such maps are obtained within seconds instead of hours.</em>
</p>
</details>
<details name="sbi">
<summary><b>At which distance did these two black holes merge?</b></summary>
<p align="center">
  <img src="docs/img/sbi/gravitational_wave.png" width="760" alt="Left: measured strain with increasing frequency and amplitude, together with a smooth waveform. Right: curved region in the plane of distance and inclination">
  <br>
  <em>GW150914, the first observed gravitational wave. Left: <a href="https://gwosc.org/events/GW150914/">measured strain</a>.
  Right: <a href="https://dcc.ligo.org/LIGO-P1800370/public">published posterior</a> of the distance and the inclination of the
  binary. For this event, <a href="https://doi.org/10.1103/PhysRevLett.127.241103">NPE</a>
  (<a href="https://arxiv.org/abs/2106.12594">arXiv</a>) agrees closely with the standard method and requires only about 20
  seconds.</em>
</p>
</details>
<details name="sbi">
<summary><b>How strong is the off-shell Higgs boson signal?</b></summary>
<p align="center">
  <img src="docs/img/sbi/higgs.png" width="760" alt="Two likelihood scans of the signal strength, expected and observed. In both panels, the curve of the density ratios is narrower than that of the histogram">
  <br>
  <em>Likelihood scan of the off-shell signal strength, based on the
  <a href="https://doi.org/10.17182/hepdata.156805">public tables</a> of ATLAS. Left: result expected in the Standard Model, i.e.,
  for a dataset that is equal to its prediction. Right: result observed with the measured data, which is more precise than expected. This difference is compatible with a statistical
  fluctuation (1.2σ). In both cases, SBI constrains the signal strength more precisely than the previous analysis with a histogram.</em>
</p>
</details>
<details name="sbi">
<summary><b>How strongly does matter cluster in the universe?</b></summary>
<p align="center">
  <img src="docs/img/sbi/galaxies.png" width="760" alt="Left: map of galaxies with clusters, filaments, and empty regions. Right: three measurements of the matter density and the fluctuation amplitude, where the first one has the largest uncertainties">
  <br>
  <em>Left: galaxies of the <a href="https://data.sdss.org/sas/dr12/boss/lss/">BOSS survey</a>. Right: constraints on two
  cosmological parameters, <a href="https://doi.org/10.1038/s41550-024-02344-2">obtained with NPE</a>
  (<a href="https://arxiv.org/abs/2310.15246">arXiv</a>) from three different summaries of the galaxy distribution.</em>
</p>
</details>
<details name="sbi">
<summary><b>What is the composition of the atmosphere of this exoplanet?</b></summary>
<p align="center">
  <img src="docs/img/sbi/exoplanet.png" width="760" alt="Left: transmission spectrum with broad water bands and a pronounced carbon dioxide feature at 4.3 micrometers. Right: two compatible results for the carbon-to-oxygen ratio and the metallicity">
  <br>
  <em>Left: <a href="https://doi.org/10.5281/zenodo.10161743">spectrum</a> of the planet WASP-39 b, measured with the James Webb
  Space Telescope. Right: composition of its atmosphere, inferred in a <a href="https://arxiv.org/abs/2611.23818">recent
  preprint</a> with NPE and with nested sampling.</em>
</p>
</details>
<details name="sbi">
<summary><b>Which simulation parameters reproduce the calibration data?</b></summary>
<p align="center">
  <img src="docs/img/sbi/tuning.png" width="760" alt="Left: spectrum of calibration data, which agrees with the simulation after the tuning but not before it. Right: narrow, tilted posterior region of two parameters around the true values">
  <br>
  <em>Tuning of a detector simulation with the public network of <a href="https://doi.org/10.1038/s42005-026-02499-6">this
  publication</a> (<a href="https://arxiv.org/abs/2507.23297">arXiv</a>). Left: simulated calibration data of a neutron source,
  compared with the simulation before and after the tuning. Right: posterior of Birks' coefficient and the light yield.</em>
</p>
</details>
<details name="sbi">
<summary><b>Where in the detector did this event occur?</b></summary>
<p align="center">
  <img src="docs/img/sbi/event.gif" width="760" alt="Animation: photons spread from a vertex near the edge of the detector and are detected by the PMTs. Then samples of the posterior accumulate in an enlarged square around the vertex">
  <br>
  <em>Subject of this project. Left: photons of a simulated event and the charges measured by the PMTs. Right: posterior of the
  vertex, which NPE infers from the charges and the first hit times.</em>
</p>
</details>

## The project

The project consists of an introduction and three blocks, each of which builds on the previous one.

| part | question | result |
|---|---|---|
| Introduction | What does the detector measure, and how does a network learn a posterior? | an understanding of the light propagation and of NPE, with three small simulators from different areas of physics |
| 1. Reconstruction | Where did an event occur, and how much energy was deposited? | the precision of a classical fit and of NPE from the center to the edge of the detector |
| 2. Reliability | Are the posteriors correct? | the coverage of the posteriors, and a network that is trained with a tuned simulation |
| 3. Oscillation | What are the values of the oscillation parameters? | $\sin^2 \theta_{12}$ and $\Delta m^2_{21}$ from three different analyses, and a comparison of their precision and bias |

<p align="center">
  <img src="docs/img/contour.gif" width="794" alt="Animation: the number of events increases. The energy spectrum approaches the best-fit curve, which is far below the expectation without oscillation, and the contour of the two oscillation parameters shrinks around the true values">
  <br>
  <em>Result of the third block. Top left: energy spectrum of the events within 16 m of the center, compared with the best fit
  and with the expectation without oscillation. About 15% of these events are background, mainly from cosmogenic isotopes and
  geoneutrinos. Bottom left: energy and radius of all events, where the accidental coincidences are concentrated close to the
  edge. Right: constraints on the oscillation parameters from the posteriors of all events. The star marks the true values of
  this simulated dataset.</em>
</p>

All data of this project are simulated. In an experiment, however, the simulation never describes the detector exactly. To
include this difficulty, the data that you analyze are generated with a slightly modified detector. The modification and the
oscillation parameters of these data are not disclosed, and you determine both during the project.

## Getting started

The project requires Python 3.10 or newer and runs on a laptop without a graphics card. The following commands are for Linux and
macOS. The commands for Windows and solutions to common problems are given in [docs/install.md](docs/install.md).
In Google Colab, the notebooks run without an installation. The links are on the
[website](https://sci-sbi.github.io/ai-hep-school-2026/project/notebooks.html).

```bash
git clone https://github.com/sci-sbi/ai-hep-school-2026.git
cd ai-hep-school-2026/project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[notebooks]"
python examples/make_data.py          # simulates the events, about three minutes on eight cores
python -m jupyter lab                 # opens the notebooks
```

We recommend working through the notebooks in the following order, using copies (e.g., `my_1_reconstruction.ipynb`), so that the
originals remain unchanged.

| notebook | content | recommended reading |
|---|---|---|
| [0a_detector.ipynb](notebooks/0a_detector.ipynb) | response of the detector and energy spectrum of the antineutrinos | [The detector and the neutrinos](docs/detector.md) |
| [0b_npe.ipynb](notebooks/0b_npe.ipynb) | NPE for a detector event, a gravitational wave, and a magnet | [Simulation-based inference](docs/sbi.md), [Machine learning for this project](docs/machine_learning.md) |
| [1_reconstruction.ipynb](notebooks/1_reconstruction.ipynb) | classical fit and NPE for the energy and the vertex | [Statistical methods](docs/statistics.md) |
| [2_reliability.ipynb](notebooks/2_reliability.ipynb) | coverage, calibration data, and tuning of the simulation | |
| [3_oscillation.ipynb](notebooks/3_oscillation.ipynb) | three measurements of the oscillation parameters | |

Further literature on each topic is listed in [docs/reading.md](docs/reading.md).

You can ask questions at any time, also after the school, in the [issues](https://github.com/sci-sbi/ai-hep-school-2026/issues) of this
repository or by email: arsenii.gavrikov@sjtu.edu.cn

## The package

The notebooks are based on the package `neutrino_sbi`, which contains the simulation of the detector, NPE, and a classical
reconstruction. The following example simulates events, trains a network, and reconstructs a single event:

```python
from neutrino_sbi import Detector, Reconstruction, draw_uniform, simulate

detector = Detector()
events = simulate(draw_uniform(20_000, detector, seed=1), detector, seed=1)  # training events with known truth
network = Reconstruction(detector)
network.fit(events, epochs=10)  # a short training on the energy and the vertex

event = simulate([[3.0, 12.0, 5.0]], detector, seed=2)  # 3 MeV at x = 12 m, y = 5 m
samples = network.sample(event, 1000)  # 1000 samples of (E, x, y) from the posterior
print(samples.mean(axis=0).round(2), samples.std(axis=0).round(2))
```

The example runs in less than half a minute and yields an energy of 3.1 ± 0.2 MeV and a vertex at x = 12.3 ± 1.0 m and y = 5.1 ±
0.6 m. With more training events, the precision improves considerably.

## License

The code and the texts are released under the [MIT license](LICENSE). If you use this material, please cite it as described in
[CITATION.cff](../CITATION.cff). The sources of the figures that show data or results of other groups are given in the captions.
