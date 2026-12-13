"""The standalone launcher: sets up FaradEye's own Python environment on first run, then starts
FaradEye in it.

Everything in this package runs on the Python that started the launcher, before any of
FaradEye's dependencies exist, so it uses the standard library only (``tests/core/test_layering.py``
checks). It also has to get far enough on an older Python to say which one FaradEye needs, so
it keeps to syntax Python 3.8 understands.
"""
