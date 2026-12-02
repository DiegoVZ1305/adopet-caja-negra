import pytest


def pytest_collection_modifyitems(items):
    # Todo lo que esta en esta carpeta lleva la marca "unitarias", para poder
    # correrlas aparte: pytest -m unitarias
    for item in items:
        if "unitarias" in item.path.parts:
            item.add_marker(pytest.mark.unitarias)
