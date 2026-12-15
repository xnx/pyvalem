"""
The MolecularTermSymbol class, representing a molecular term symbol, with
methods for parsing a string into quantum numbers and labels, creating
an HTML representation of the term symbol, etc.
"""

import unicodedata

import pyparsing as pp

from pyvalem._grammar import uint
from pyvalem._utils import float_to_fraction, parse_fraction
from pyvalem.states._base_state import (
    State,
    StateParseError,
    StateValidationError,
)

orbital_irrep_labels = (
    "Σ-",
    "Σ-u",
    "Σ-g",
    "SIGMA-",
    "SIGMA-u",
    "SIGMA-g",
    "Σ+",
    "Σ+u",
    "Σ+g",
    "SIGMA+",
    "SIGMA+u",
    "SIGMA+g",
    "Π",
    "Πu",
    "Πg",
    "PI",
    "PIu",
    "PIg",
    "Δ",
    "Δu",
    "Δg",
    "DELTA",
    "DELTAu",
    "DELTAg",
    "Φ",
    "Φg",
    "Φu",
    "PHI",
    "PHIg",
    "PHIu",
    "Γ",
    "Γg",
    "Γu",
    "GAMMA",
    "GAMMAg",
    "GAMMAu",
    "A",
    "A'",
    'A"',
    "A1",
    "A'1",
    'A"1',
    "A2",
    "A'2",
    'A"2',
    "A3",
    "Ag",
    "A'g",
    'A"g',
    "A1g",
    "A2g",
    "A3g",
    "Au",
    "A'u",
    'A"u',
    "A1u",
    "A2u",
    "A3u",
    "B",
    "B'",
    'B"',
    "B1",
    "B2",
    "B3",
    "Bg",
    "B'g",
    'B"g',
    "B1g",
    "B2g",
    "B3g",
    "Bu",
    "B'u",
    'B"u',
    "B1u",
    "B2u",
    "B3u",
    "E",
    "E'",
    'E"',
    "E1",
    "E'1",
    'E"1',
    "E2",
    "E'2",
    'E"2',
    "E3",
    "E'3",
    'E"3',
    "E4",
    "E5",
    "E6",
    "E7",
    "Eg",
    "E'g",
    'E"g',
    "E1g",
    "E2g",
    "E3g",
    "Eu",
    "E'u",
    'E"u',
    "E1u",
    "E2u",
    "E3u",
    "T",
    "T1",
    "T2",
    "Tg",
    "T1g",
    "T2g",
    "Tu",
    "T1u",
    "T2u",
    "G",
    "Gg",
    "Gu",
    "H",
    "Hg",
    "Hu",
)

greek_letters = {
    "SIGMA-": "Σ-",
    "SIGMA-u": "Σ-u",
    "SIGMA-g": "Σ-g",
    "SIGMA+": "Σ+",
    "SIGMA+u": "Σ+u",
    "SIGMA+g": "Σ+g",
    "PI": "Π",
    "PIu": "Πu",
    "PIg": "Πg",
    "DELTA": "Δ",
    "DELTAu": "Δu",
    "DELTAg": "Δg",
    "PHI": "Φ",
    "PHIg": "Φg",
    "PHIu": "Φu",
    "GAMMA": "Γ",
    "GAMMAg": "Γg",
    "GAMMAu": "Γu",
}

latex_terms = {
    "Σ": r"\Sigma",
    "Π": r"\Pi",
    "Δ": r"\Delta",
    "Φ": r"\Phi",
    "Γ": r"\Gamma",
}

integer = uint
molecule_Smult = integer.set_results_name("Smult")
molecule_irrep = pp.one_of(orbital_irrep_labels).set_results_name("irrep")
molecule_Omegastr = (
    pp.Combine(pp.Optional(pp.one_of(("+", "-"))) + integer)
    + pp.Optional(pp.Suppress("/") + "2")
).set_results_name("Omegastr")
molecule_term = (
    molecule_Smult + molecule_irrep + pp.Optional(pp.Suppress("_") + molecule_Omegastr)
)

# The combining diacritics allowed on the letters of a term label: a tilde, as
# for the states of polyatomic molecules (X̃, Ã), and a macron (HH̄).
label_diacritics = {"\u0303": "tilde", "\u0304": "bar"}
# Term Symbol label can be one or more letters, each perhaps with a diacritic,
# (perhaps followed by ' or "), such as X, A', EF and X̃ ...
term_label_let = pp.Regex(
    r"(?:[A-Za-z][{}]?)+['\"]?".format("".join(label_diacritics))
).set_results_name("term_label")
# ... or a number. The open bracket is required but suppressed to distinguish
# this type of term label from the spin multiplicity.
term_label_num = integer.set_results_name("term_label") + pp.Suppress("(")

# The term symbol may be enclosed in parentheses, which must be balanced, and
# which a numeric term label requires.
molecule_term_with_label = (
    (term_label_num + molecule_term + pp.Suppress(")") + pp.StringEnd())
    | (
        pp.Optional(term_label_let)
        + (pp.Suppress("(") + molecule_term + pp.Suppress(")") | molecule_term)
    )
    + pp.StringEnd()
).leave_whitespace()


class MolecularTermSymbolError(StateParseError):
    pass


class MolecularTermSymbolValidationError(
    MolecularTermSymbolError, StateValidationError
):
    pass


class MolecularTermSymbol(State):
    def __init__(self, state_str):
        super().__init__(state_str)
        self.Smult = None
        self.S = None
        self.irrep = None
        self.term_label = None
        self.Omega = None
        self._parse_state(state_str)

    def _parse_state(self, state_str):
        # NB decompose letters with diacritics, such as Ã, into a letter and a
        # combining character.
        state_str = unicodedata.normalize("NFD", state_str)
        try:
            components = molecule_term_with_label.parse_string(
                state_str, parse_all=True
            )
        except pp.ParseException as err:
            raise MolecularTermSymbolError(
                "Invalid molecular term symbol syntax: {0}".format(state_str)
            ) from err
        self.Smult = int(components.Smult)
        if self.Smult < 1:
            raise MolecularTermSymbolValidationError(
                "Invalid spin multiplicity in {}".format(state_str)
            )
        self.S = (self.Smult - 1) / 2
        irrep = components.irrep
        if irrep in greek_letters:
            self.state_str = self.state_str.replace(irrep, greek_letters[irrep])
            irrep = greek_letters[irrep]

        self.irrep = irrep
        self.term_label = components.term_label or None
        self.Omega = parse_fraction(components.Omegastr)

    @staticmethod
    def _irrep_html(irrep):
        irrep_chunks = []
        if "+" in irrep or "-" in irrep:
            irrep_chunks.append("{0:s}<sup>{1:s}</sup>".format(irrep[0], irrep[1]))
            next_idx = 2
        elif '"' in irrep or "'" in irrep:
            irrep_chunks.append(irrep[0:2])
            next_idx = 2
        else:
            irrep_chunks.append(irrep[0])
            next_idx = 1
        if irrep[next_idx:] != "":
            irrep_chunks.append("<sub>{:s}</sub>".format(irrep[next_idx:]))
        return "".join(irrep_chunks)

    @staticmethod
    def _irrep_latex(irrep):
        irrep_chunks = []
        if "+" in irrep or "-" in irrep:
            irrep_chunks.append(r"\Sigma^{:s}".format(irrep[1]))
            next_idx = 2
        elif '"' in irrep:
            irrep_chunks.append(irrep[0] + "''")
            next_idx = 2
        elif "'" in irrep:
            irrep_chunks.append(irrep[0:2])
            next_idx = 2
        else:
            symbol = irrep[0]
            symbol = latex_terms.get(irrep[0]) or symbol
            irrep_chunks.append(symbol)
            next_idx = 1
        if irrep[next_idx:] != "":
            irrep_chunks.append("_{{{:s}}}".format(irrep[next_idx:]))
        return "".join(irrep_chunks)

    @staticmethod
    def _label_latex(label):
        """Return the LaTeX of a term label: X̃ is \\tilde{X}, H̄ is \\bar{H}."""
        chunks = []
        for c in label:
            if c in label_diacritics:
                chunks[-1] = "\\{}{{{}}}".format(label_diacritics[c], chunks[-1])
            else:
                chunks.append(c)
        return "".join(chunks)

    @property
    def html(self):
        """Return an HTML representation of the MolecularTermSymbol."""

        # TODO Handle terms with superscripts and subscripts more gracefully.

        html_chunks = []
        if self.term_label is not None:
            html_chunks.append("{:s}".format(self.term_label))
        html_chunks.append(
            "<sup>{0:d}</sup>{1:s}".format(self.Smult, self._irrep_html(self.irrep))
        )
        if self.Omega is not None:
            omegastr = float_to_fraction(self.Omega)
            html_chunks.append("<sub>{0:s}</sub>".format(omegastr))
        return "".join(html_chunks)

    @property
    def latex(self):
        """Return an LaTeX representation of the MolecularTermSymbol."""

        latex_chunks = []
        if self.term_label is not None:
            latex_chunks.append(self._label_latex(self.term_label))
        latex_chunks.append(
            "{{}}^{{{:d}}}{:s}".format(self.Smult, self._irrep_latex(self.irrep))
        )
        if self.Omega is not None:
            omegastr = float_to_fraction(self.Omega)
            # NB avoid double underscore if we have a subscript already.
            latex_chunks.append("{{}}_{{{:s}}}".format(omegastr))

        return "".join(latex_chunks)

    def __repr__(self):
        """The canonical form of the term symbol: a label is followed by the term
        in parentheses, Greek letters are used for the irreducible representations
        of linear molecules, and Ω is written as an integer or a fraction with an
        odd numerator."""
        term = "{}{}".format(self.Smult, self.irrep)
        if self.Omega is not None:
            term += "_" + float_to_fraction(self.Omega)
        # NB without parentheses, a G, H or T term would be an atomic term symbol.
        if self.term_label is not None or self.irrep in ("G", "H", "T"):
            return "{}({})".format(self.term_label or "", term)
        return term
