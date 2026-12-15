"""
The state types defined by PyValem, for tests that must cover all of them.
"""

from pyvalem.states import State


def state_types(cls=State):
    """Return every subclass of `cls` that PyValem defines, however indirect."""
    types = []
    for subclass in cls.__subclasses__():
        if subclass.__module__.startswith("pyvalem."):
            types.append(subclass)
        types.extend(state_types(subclass))
    return types
