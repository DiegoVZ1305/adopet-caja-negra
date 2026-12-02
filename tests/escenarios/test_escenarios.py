"""Convierte cada escenario de features/*.feature en una prueba de pytest.

Los pasos estan en conftest.py de esta misma carpeta.
"""

import pytest
from pytest_bdd import scenarios

pytestmark = pytest.mark.escenarios

scenarios("features")
