import importlib

import pytest


@pytest.mark.parametrize("module", ["aerospace_toolkit", "numpy", "scipy", "matplotlib"])
def test_project_imports(module):
    importlib.import_module(module)
