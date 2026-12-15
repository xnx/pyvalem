# Contributing to PyValem

Questions, bug reports, corrections to the documentation and pull requests are
all welcome. Each is made through the project's GitHub repository,
https://github.com/xnx/pyvalem.

## Support

Questions about using PyValem, or about whether a particular string is valid in
its notation, can be asked by opening an
[issue](https://github.com/xnx/pyvalem/issues). The
[documentation](https://pyvalem.readthedocs.io/) and the specification of the
notation, [`spec/notation.md`](spec/notation.md), may already answer them.

## Reporting problems

Bugs are reported as [issues](https://github.com/xnx/pyvalem/issues). A useful
report gives:

- the versions of PyValem (`pyvalem.__version__`) and of Python;
- the string that was parsed, copied exactly rather than retyped: many states
  contain non-ASCII characters such as `Σ`, and a precomposed letter such as `Ã`
  looks the same as its decomposed form but is a different string;
- what PyValem did, with the full traceback if it raised an exception, and what
  it should have done.

If PyValem accepts a string that the specification says is invalid, or the
reverse, the report should name the section of `spec/notation.md` concerned.

## Development environment

Fork the repository on GitHub and clone the fork. In a new virtual environment
(Python 3.11 or later), install PyValem in editable mode with its development
dependencies, which needs pip 25.1 or later:

```
python3 -m pip install -e . --group dev
```

## Tests

The tests are run from the root of the repository:

```
pytest
```

Besides the unit tests in `tests/`, this runs the docstrings, the code in
`README.rst` and in the documentation (`docs/source/`) as doctests, the scripts
in `examples/` (whose output must match `examples/output/`), and the
specification's test vectors. Warnings are treated as errors. The continuous
integration runs the tests on Python 3.11 to 3.15, and with the oldest supported
version of pyparsing (3.1.0).

## Code style

The code is linted and formatted by [ruff](https://docs.astral.sh/ruff/), at the
version pinned in the `dev` dependency group:

```
ruff check
ruff format
```

Docstrings follow the
[numpydoc](https://numpydoc.readthedocs.io/en/latest/format.html) style.

## Specification

The notation is specified independently of Python, in `spec/notation.md`, and
the test vectors in `spec/tests/` are part of the specification. A change to the
strings that PyValem accepts, or to the canonical forms, HTML or LaTeX that it
produces, is therefore a change to the specification, and its pull request must
update `spec/notation.md` and the test vectors to match. Such a change should be
discussed in an issue first, because databases that store species and states in
their canonical forms would have to migrate their data.

## Documentation

The documentation is written in reStructuredText, in `docs/source/`, and is
built by Sphinx:

```
python3 -m pip install --group docs
make -C docs html
```

The HTML is written to `docs/_build/html/`. Read the Docs builds the published
documentation from the `main` branch.

## Pull requests

Pull requests are made against the `main` branch. Each should make one change,
with tests for any new behaviour or fixed bug, and pass the tests and both ruff
commands above. Larger changes are best proposed in an issue before the work is
done.

## Licence

PyValem is licensed under the Apache License, Version 2.0. Under section 5 of
the licence, any contribution intentionally submitted for inclusion in PyValem
is licensed under the same terms, unless its author states otherwise.
