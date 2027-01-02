# From the light of a single event to neutrino oscillation

Reactor neutrino experiments determine the parameters of neutrino oscillation from the energy spectrum of antineutrinos.
For this purpose, the energy and the vertex of each event are reconstructed from the light that reaches the photomultiplier
tubes (PMTs). Near the edge of the detector, this reconstruction is difficult, because a part of the light is trapped by
total reflection.

**How precisely can you measure neutrino oscillation if you use every event, also near the edge?** In this project, you
answer this question with neural posterior estimation (NPE), a method of simulation-based inference (SBI). You work with a
very simplified, two-dimensional liquid scintillator detector, inspired by the JUNO detector.

<p align="center">
  <img src="img/photons.gif" width="660" alt="Animation: 300 photons spread from a vertex near the edge of a circular detector. Some of them are scattered or absorbed, and others are reflected repeatedly along the edge. The photomultiplier tubes that detect photons turn from black to green">
  <br>
  <em>300 photons of an event near the edge of the detector, where each line is the path of one photon. A part of the light is
  trapped by total reflection at the water (green squares) and arrives late.</em>
</p>

## What you build

You work at your own pace, alone or in a group. The project takes about 14 hours. Work through the five notebooks in this
order, because each block builds on the previous one:

{{table of notebooks}}

At the end, you have a measurement of two oscillation parameters, $\sin^2 \theta_{12}$ and $\Delta m^2_{21}$:

<p align="center">
  <img src="img/contour.gif" width="794" alt="Animation: the number of events increases. The energy spectrum approaches the best-fit curve, which is far below the expectation without oscillation, and the contour of the two oscillation parameters shrinks around the true values">
  <br>
  <em>Result of the third block for a simulated dataset with known parameters. Top left: energy spectrum of the events within
  16 m of the center. Bottom left: energy and radius of all events. Right: constraints on the oscillation parameters from the
  posteriors of all events. The star marks the true values of this dataset.</em>
</p>

The data that you analyze are generated with a slightly modified detector, because a simulation never describes a detector
exactly. The modification and the oscillation parameters of these data are not disclosed. You determine both during the
project.

## How to begin

1. [Start](start.html): open the project in Google Colab, or install it on your computer.
2. [Notebooks](notebooks.html): the five notebooks, with the recommended reading for each of them.
3. Background: [the detector](detector.html), [simulation-based inference](sbi.html), [machine learning](machine_learning.html),
   [statistics](statistics.html), and a [reading list](reading.html). No previous knowledge of neutrino physics is required.

## Questions

You can ask at any time, also after the school. Open an [issue](https://github.com/{{repository}}/issues), if you have a
GitHub account, or write an email to <arsenii.gavrikov@sjtu.edu.cn>. Say which notebook and which task you are working on.
