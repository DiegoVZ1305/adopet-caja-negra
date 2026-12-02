"""Acceso a rutas protegidas (TestRail S6 y CP-007).

Sin sesion, escribir una ruta interna en la barra de direcciones tiene que
devolver al login. Es la prueba de caja negra mas directa de la seguridad:
no mira como esta hecho el control, solo que funciona.
"""

import pytest

from paginas.base import ESPERA_ARRANQUE_MS
from paginas.login import PaginaLogin

pytestmark = pytest.mark.acceso


@pytest.mark.parametrize(
    "ruta",
    ["/home", "/pets", "/shelters", "/donations", "/admin", "/manage-pets"],
)
def test_sin_sesion_una_ruta_interna_vuelve_al_login(page, base_url, ruta):
    page.goto(f"{base_url}/#{ruta}")
    login = PaginaLogin(page, base_url)
    login.debe_estar_en("/login", timeout_ms=ESPERA_ARRANQUE_MS)
    login.debe_mostrar("Bienvenido de nuevo")


@pytest.mark.sesion
def test_cp029_adoptante_no_entra_a_rutas_de_administracion(pagina_login, cuenta_de_prueba):
    correo, contrasena = cuenta_de_prueba
    pagina_login.iniciar_sesion(correo, contrasena)
    pagina_login.debe_estar_en("/home")

    pagina_login.page.goto(f"{pagina_login.base_url}/#/admin")
    pagina_login.debe_estar_en("/home")
