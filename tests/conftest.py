"""Load src/ as the package `ppgsignalproc`, so the tests run without installing it."""

import importlib.util
import sys
from pathlib import Path

SRC = Path(__file__).parents[1] / "src"
spec = importlib.util.spec_from_file_location(
    "ppgsignalproc", SRC / "__init__.py", submodule_search_locations=[str(SRC)])
module = importlib.util.module_from_spec(spec)
sys.modules["ppgsignalproc"] = module
spec.loader.exec_module(module)
