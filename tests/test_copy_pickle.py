"""
Unit tests for copying and pickling PyValem's objects.
"""

import copy
import pickle
import unittest

from pyvalem import Formula, Reaction, StatefulSpecies, states

from .state_types import state_types

# An example of every state type, written in a form that parsing changes where
# that is possible, so that a copy must keep the parsed state, not the input.
STATES = {
    "AtomicConfiguration": "1s2.2s2.2p6.3s1",
    "AtomicTermSymbol": "2Po_3/2",
    "CompoundLSCoupling": "4f10(5I)6s(6I)",
    "DiatomicMolecularConfiguration": "1sigmag2.1sigmau1",
    "GenericExcitedState": "3*",
    "J1J2_Coupling": "(3/2,1/2)_1",
    "J1K_LK_Coupling": "2[3/2]o_2",
    "KeyValuePair": "n=3",
    "MolecularTermSymbol": "X1SIGMA+g",
    "RacahSymbol": "5s'[1/2]_1",
    "RotationalState": "J=1.5",
    "VibrationalState": "2v1+v3",
}


def examples():
    """Return an example of every state type, and of formulas, species and
    reactions."""
    objects = [getattr(states, name)(s) for name, s in STATES.items()]
    objects += [
        Formula("(13C)H3+"),
        Formula("CuSO4.5H2O"),
        StatefulSpecies("CO X(1Σ+);v=1;J=2"),
        Reaction("e- + N2 X(1SIGMA+g);v=0 -> N2 X(1Σ+g);v=1 + e-"),
    ]
    return objects


class CopyPickleTest(unittest.TestCase):
    def assertCopied(self, copied, obj):
        self.assertIsNot(copied, obj)
        self.assertIs(type(copied), type(obj))
        self.assertEqual(copied, obj)
        self.assertEqual(hash(copied), hash(obj))
        self.assertEqual(repr(copied), repr(obj))
        self.assertEqual(copied.html, obj.html)
        self.assertEqual(copied.latex, obj.latex)

    def test_examples_cover_every_state_type(self):
        self.assertEqual(set(STATES), {cls.__name__ for cls in state_types()})

    def test_copy(self):
        for obj in examples():
            with self.subTest(obj=repr(obj)):
                self.assertCopied(copy.copy(obj), obj)
                self.assertCopied(copy.deepcopy(obj), obj)

    def test_pickle(self):
        for obj in examples():
            for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
                with self.subTest(obj=repr(obj), protocol=protocol):
                    copied = pickle.loads(pickle.dumps(obj, protocol))
                    self.assertCopied(copied, obj)

    def test_new_without_arguments(self):
        # copy and pickle create an object by calling its class's __new__
        # without arguments, and pickles made by PyValem 2.8.0 and earlier
        # can only be loaded in that way (#13).
        for cls in state_types():
            with self.subTest(cls=cls.__name__):
                self.assertIsInstance(cls.__new__(cls), cls)


if __name__ == "__main__":
    unittest.main()
