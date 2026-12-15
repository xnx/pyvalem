---
title: 'PyValem: a Python package for parsing and validating a notation for atomic and molecular species, states and reactions'
tags:
  - Python
  - atomic physics
  - molecular physics
  - spectroscopy
  - plasma physics
  - databases
authors:
  - name: Christian Hill
    orcid: 0000-0001-6604-0126
    affiliation: 1
affiliations:
  - name: University College London, London, United Kingdom
    index: 1
    ror: 02jx3x895
date: 15 December 2026
bibliography: paper.bib
---

# Summary

Databases of atomic and molecular data, such as the spectroscopic line lists
used to model planetary atmospheres and the cross sections used to model
plasmas, refer to many thousands of atoms, ions and small molecules, often in a
particular quantum state. PyValem is a Python package that parses a plain-text
notation for these species, their states and the reactions between them, such
as `CuSO4.5H2O` (copper(II) sulphate pentahydrate), `CO X(1Σ+) v=1 J=2` (carbon monoxide in its ground electronic
state, with vibrational quantum number $v = 1$ and rotational quantum number
$J = 2$) and `e- + CO2 -> CO + O-` (electron impact dissociative attachment of carbon dioxide).

From such a string, PyValem derives the quantities that the notation encodes,
such as the mass, charge and stoichiometric formula of a species and the
angular momentum quantum numbers of a state. It checks that the string is
valid, that its states are physically possible, and that a reaction conserves
atoms and charge. It writes each species, state and reaction in a *canonical
form* (a single, standard way of writing it), so that valid strings written
differently can be recognised as the same, and it produces HTML and LaTeX for
display. The notation is specified independently of Python, with test vectors
against which other implementations can be checked.

# Statement of need

Atomic and molecular data are produced by many groups and used throughout
physics and chemistry and their applications: in chemical kinetics, astrophysics, planetary science, atmospheric chemistry, plasma physics, combustion and radiation physics to name only a few. Each database labels species and states in its own way, usually as free text
that varies between data sets, and sometimes within them: `X(1Σ+g)` and
`X1SIGMAg+`, for example, denote the same molecular term. Free-text labels
cannot be validated, compared or merged reliably, and must be rewritten by hand
for display. The XML Schema for Atoms, Molecules and Solids (XSAMS), used by the
Virtual Atomic and Molecular Data Centre [@Dubernet2016], can describe states in
detail, but it is a format for exchanging data between programs rather than a
notation that people read and write. Chemical identifiers such as SMILES
[@Weininger1988] and InChI [@Heller2015] encode molecular structure, but not quantum
states and are difficult to read and write by hand. A review of the data needed by the Ariel space mission found that, for astrophysical spectroscopy, "there is no entirely satisfactory and easy-to-use standard for small molecules" [@Chubb2024].

PyValem provides a notation that is compact enough to write by hand or type into
a search box, together with a reference implementation that turns it into
structured data. It is intended for the curators and developers of atomic and
molecular databases; for the developers of models that read their data, such as
collisional-radiative models (models of the populations of the energy levels of
atoms and ions in a plasma); and for researchers who need to validate, compare
or typeset species and states.

# State of the field

Several Python packages parse chemical formulas. ChemPy [@Dahlgren2018] computes
masses and balances chemical equations, and the `Composition` class of pymatgen
[@Ong2013] serves materials science. Cheminformatics toolkits such as Open Babel
[@OBoyle2011] work with molecular structure, read from SMILES or InChI strings.
None of these packages parses quantum states, such as electronic configurations
(the occupancies of the orbitals), term symbols (labels for the total spin and
orbital angular momenta) or vibrational and rotational quantum numbers, or
checks them: for example, that the $J$ of an atomic term symbol of a light atom or ion lies between $|L - S|$ and $L + S$, or that an atomic configuration has as many electrons as its atom or ion. The state notation, its validation and the conservation
checks on reactions between species in particular states are outside the scope
of these packages, which is why PyValem is a separate package rather than an
extension of one of them. Its notation grew out of the state designations of the ExoMol database [@Tennyson2024].

# Software design

`Formula`, the first of PyValem's main classes, parses a chemical formula,
including isotopes and isotopologues (e.g. `(13C)H3Cl`), charges (e.g. `CO3-2`), hydrates (e.g. `CuSO4.5H2O`), structural prefixes and locants (e.g. `cis-1,2-CHFCHF`), and the electron (`e-`) and
photon (`hν`). Twelve subclasses of `State` represent the types of state, among
them atomic configurations, atomic and molecular term symbols, diatomic
molecular configurations, vibrational and rotational states, Racah symbols, and
J1K and J1J2 couplings. `StatefulSpecies` combines a formula with its states, and `Reaction` combines stateful species representing reactants and products with their stoichiometric coefficients.

The grammars are written with pyparsing [@McGuire2007], which gives them the
semantics of a *parsing expression grammar* [PEG, @Ford2004]: alternatives are
tried in order, the first match is taken, and repetition is greedy. A PEG cannot
be ambiguous, so every string has at most one reading: `SiO22H2O`, for example,
contains 23 oxygen atoms, whereas the hydrate is written `SiO2.2H2O`. A state is
classified by trying each type in a fixed order, so that `18v1` is read as a
vibrational state rather than an atomic configuration. The keys `J`, `v` and `ν`
are reserved for rotational and vibrational states, and a string that matches a
type but describes something impossible is reported as invalid, rather than
being accepted as a looser type. Errors are of two kinds, both subclasses of
`PyValemError`, which is itself a `ValueError`: syntax errors, for strings that
do not match the grammar, and validation errors, for strings that do but are
physically impossible, such as `1s3` (three electrons in an s subshell) or
`2P_5/2` (a value of $J$ that $L = 1$ and $S = 1/2$ do not allow).

Since version 3.0, parsing is strict: whitespace inside a formula or a state,
leading zeros, and a bare number for a vibrational state (`2` for `v=2`) are
errors. Whitespace separates a formula from its states, and a bare number could
denote either a vibrational or a rotational quantum number, so accepting them
would make some strings ambiguous. Version 2.10 warned about such input before
version 3.0 rejected it.

Different ways of writing the same species or state give the same canonical
form, which is returned by Python's `repr()` method: `H+1` is written `H+`, `X1SIGMA+g` is written `X(1Σ+g)`, and the states of a species are listed in a fixed order of
their types. In a reaction, electrons and photons are moved to the start of the
reactants and the end of the products, but the other species keep the order in
which they are written. Databases can therefore use canonical forms as keys, and
detect duplicate entries. A formula also has a *slug* (a string that is safe to
use in URLs and file names), which is kept the same between versions because it
may appear in stored links.

```python
from pyvalem import Reaction, StatefulSpecies

term = StatefulSpecies("Na 3p 2Po_3/2").states[1]
term.S, term.L, term.J, term.parity  # (0.5, 1, 1.5, 'o')

repr(Reaction("e- + N2 X(1SIGMA+g) v=0 -> N2 v=1;X(1Σ+g) + e-"))
# 'e- + N2 X(1Σ+g);v=0 → N2 X(1Σ+g);v=1 + e-'

Reaction("e- + CO2 -> CO + O")
# ReactionChargeError: Charge not preserved for reaction: e- + CO2 -> CO + O
```

The notation is specified in a document independent of Python,
`spec/notation.md`, with 304 test vectors in JSON. Each vector gives an input
and either the kind of error it contains or the canonical form and other
properties of what it describes. PyValem's test suite runs the vectors, together
with unit tests, the examples in the documentation, and property-based tests
written with Hypothesis [@MacIver2019], which check, for example, that parsing a
canonical form gives the same canonical form. Other implementations can be
checked against the same vectors.

The HTML and LaTeX that PyValem produces let applications display species and
reactions without further processing. The LaTeX is written for math mode, so it
can be typeset in web pages by KaTeX and in figures by Matplotlib's mathtext,
which needs no TeX installation. PyValem is written in pure Python, with
pyparsing as its only dependency, and so also runs in a web browser under
Pyodide.

# Research impact statement

PyValem's notation is used by databases of atomic and molecular data in fusion
and astrophysics:

- [CollisionDB](https://amdis.iaea.org/db/collisiondb/), the database of plasma collisional processes of the
  International Atomic Energy Agency (IAEA), which holds 122,722 data sets as of
  December 2026, stores its reactants and products in PyValem's notation. It uses
  PyValem to put reactions in canonical form, to check their charge balance and
  conservation of atoms when data are imported, and to display them in HTML and
  LaTeX [@Hill2024].
- The [ExoMol database](https://exomol.com/) of molecular line lists for exoplanet and other hot atmospheres uses PyValem's format for the `State` field of its `.states` files
  [@Tennyson2024].
- The [HITRAN](https://hitran.org) database of molecular spectroscopic parameters that is widely used in
  modelling atmospheres [@Gordon2024] adopts PyValem's syntax internally and in its API and website, HITRANonline.

# AI usage disclosure

Versions of PyValem up to 2.8.0 were written without generative AI tools.
Versions 2.9.0 to 3.1.0 were developed between 23 October and 23 November 2026
with the assistance of Claude Code (Anthropic), using the Claude Opus 5.5 model. Claude Code was
used to review the code for errors and generate its test vectors from PyValem's output; to implement the stricter
parser and the canonical forms; and to write tests, documentation and examples. The author edited and validated all AI-assisted
code, documentation and text.

# Acknowledgements

The author thanks Martin Haničinec, who in 2021 and 2022 reimplemented the `Reaction` class, reorganised the state classes into a subpackage with an abstract base class, and set up PyValem's continuous integration and the testing of the examples in its documentation.

# References 

