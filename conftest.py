"""Configuracion comun de las pruebas de caja negra de Adopet.

Este proyecto no importa nada del codigo de Adopet: solo conoce la URL donde
corre la app web. Por eso sirve para probarla en cualquier computadora.
"""

import os
import urllib.error
import urllib.request

import pytest
from dotenv import load_dotenv

from paginas.login import PaginaLogin
from paginas.registro import PaginaRegistro

load_dotenv()


@pytest.fixture(scope="session")
def base_url(request):
    """URL de la app. Prioridad: --base-url, luego BASE_URL del .env."""
    url = request.config.getoption("base_url") or os.getenv("BASE_URL")
    if not url:
        pytest.exit("Falta la URL de la app: define BASE_URL en .env o usa --base-url.")
    url = url.rstrip("/")

    # Antes de abrir 60 navegadores, comprobar que la app responde. Si no,
    # un solo mensaje claro en lugar de 60 errores iguales.
    try:
        urllib.request.urlopen(url, timeout=10).close()
    except (urllib.error.URLError, OSError, ValueError) as e:
        pytest.exit(
            f"No se puede abrir {url} ({getattr(e, 'reason', e)}).\n"
            "  - ¿Pusiste la IP real del servidor? (ipconfig en la PC servidor)\n"
            "  - ¿Esta corriendo 'python -m http.server 8090 --bind 0.0.0.0' en build\\web?\n"
            "  - ¿Las dos PCs estan en la misma red y el puerto 8090 abierto en el firewall?",
            returncode=2,
        )
    return url


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Tamano de escritorio fijo, para que todas las corridas vean lo mismo.
    return {**browser_context_args, "viewport": {"width": 1280, "height": 800}, "locale": "es-BO"}


@pytest.fixture
def pagina_login(page, base_url):
    login = PaginaLogin(page, base_url)
    login.abrir()
    return login


@pytest.fixture
def pagina_registro(page, base_url):
    registro = PaginaRegistro(page, base_url)
    registro.abrir()
    return registro


@pytest.fixture
def cuenta_de_prueba():
    """Correo y contrasena de la cuenta de prueba, o SKIP si no estan."""
    correo = os.getenv("ADOPET_CORREO", "").strip()
    contrasena = os.getenv("ADOPET_CONTRASENA", "").strip()
    if not correo or not contrasena:
        pytest.skip("Sin ADOPET_CORREO / ADOPET_CONTRASENA en .env")
    return correo, contrasena
