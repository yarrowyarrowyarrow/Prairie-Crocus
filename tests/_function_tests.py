"""
tests/_function_tests.py — plain ``test_*`` functions, run by unittest (V3.78).

Five test modules were written as bare functions with their own ``__main__``
runner (``test_terrain``, ``test_climate``, ``test_map_features``,
``test_polyculture``, ``test_property_data``: 166 tests). ``unittest``
discovers only ``TestCase`` classes, so none of them had ever run in CI or in
``scripts/run_tests.py``. V3.78 found it when a change to the slope grid broke
one and nothing said so. Each module now ends with::

    def load_tests(loader, standard_tests, pattern):
        from tests._function_tests import function_suite
        return function_suite(globals())

A function that asks for pytest's ``tmp_path`` gets a fresh folder.
"""

from __future__ import annotations

import inspect
import pathlib
import tempfile
import unittest


def _runner(fn):
    wants_tmp = "tmp_path" in inspect.signature(fn).parameters

    def run():
        if wants_tmp:
            with tempfile.TemporaryDirectory() as folder:
                fn(tmp_path=pathlib.Path(folder))
        else:
            fn()

    run.__name__ = fn.__name__
    run.__doc__ = fn.__doc__
    return run


def function_suite(namespace: dict) -> unittest.TestSuite:
    """Every ``test_*`` function in ``namespace`` (a module's globals), in
    name order, as one suite."""
    module = namespace.get("__name__", "tests")
    suite = unittest.TestSuite()
    for name, fn in sorted(namespace.items()):
        if name.startswith("test_") and inspect.isfunction(fn) \
                and fn.__module__ == module:
            suite.addTest(unittest.FunctionTestCase(
                _runner(fn), description=f"{module}.{name}"))
    return suite
