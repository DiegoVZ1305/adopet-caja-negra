"""Inicio de sesion (TestRail S1: CP-001 a CP-006).

Caja negra: los casos salen de los requisitos del formulario, no del codigo.
  - Particiones de equivalencia del correo: vacio / mal formado / valido.
  - Valores limite de la contrasena: minimo 6 caracteres.
"""

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.login


def test_la_pantalla_pide_correo_y_contrasena(pagina_login):
    pagina_login.debe_mostrar("Correo electrónico")
    pagina_login.debe_mostrar("Contraseña")
    pagina_login.debe_mostrar("Iniciar sesión")


def test_no_ofrece_recuperar_la_contrasena(pagina_login):
    pagina_login.no_debe_mostrar("Olvidaste")


def test_cp003_formulario_vacio(pagina_login):
    pagina_login.pulsar_iniciar_sesion()
    pagina_login.debe_mostrar("Ingrese su correo")
    pagina_login.debe_estar_en("/login")


# Particiones de equivalencia del correo (todas clases invalidas).
@pytest.mark.parametrize(
    "correo",
    [
        "pablo",                    # CP-004: sin arroba
        "pablo@",                   # sin dominio
        "pablo@correo",             # dominio sin punto
        "doble@@correo.com",        # dos arrobas
        "con espacio@correo.com",   # espacio en el usuario
    ],
)
def test_cp004_correo_mal_formado(pagina_login, correo):
    pagina_login.iniciar_sesion(correo, "secreta123")
    pagina_login.debe_mostrar("Correo electrónico no válido")
    pagina_login.debe_estar_en("/login")


def test_contrasena_vacia(pagina_login):
    pagina_login.escribir_correo("persona@ejemplo.com")
    pagina_login.pulsar_iniciar_sesion()
    pagina_login.debe_mostrar("Ingrese su contraseña")


# Valores limite por debajo del minimo (6).
@pytest.mark.parametrize("contrasena", ["1", "123", "12345"])
def test_cp005_contrasena_corta(pagina_login, contrasena):
    pagina_login.iniciar_sesion("persona@ejemplo.com", contrasena)
    pagina_login.debe_mostrar("Debe tener al menos 6 caracteres")
    pagina_login.debe_estar_en("/login")


def test_cp006_mostrar_y_ocultar_la_contrasena(pagina_login):
    pagina_login.escribir_contrasena("secreta123")
    # Al empezar el campo es de contrasena: el navegador oculta lo escrito.
    assert pagina_login.contrasena_oculta()

    # Flutter pinta el texto en un canvas, asi que lo observable es el boton:
    # cambia de "Mostrar" a "Ocultar" y vuelve.
    # (Flutter repite el tooltip en el nombre: "Ocultar Ocultar", por eso
    # no se exige coincidencia exacta.)
    mostrar = pagina_login.page.get_by_role("button", name="Mostrar")
    ocultar = pagina_login.page.get_by_role("button", name="Ocultar")

    mostrar.click()
    expect(ocultar).to_be_visible()
    expect(mostrar).to_have_count(0)

    ocultar.click()
    expect(mostrar).to_be_visible()


def test_el_enlace_registrate_lleva_al_registro(pagina_login):
    pagina_login.page.get_by_role("button", name="Regístrate").click()
    # La app abre el registro encima del login sin cambiar la URL
    # (sigue en #/login), asi que se comprueba por lo que se ve.
    pagina_login.debe_mostrar("Únete a la comunidad AdoPet")


# --- Con la cuenta de prueba (se saltan si no hay credenciales en .env) ----


@pytest.mark.sesion
def test_cp001_iniciar_sesion_correctamente(pagina_login, cuenta_de_prueba):
    correo, contrasena = cuenta_de_prueba
    pagina_login.iniciar_sesion(correo, contrasena)
    pagina_login.debe_estar_en("/home")


@pytest.mark.sesion
def test_cp002_contrasena_incorrecta(pagina_login, cuenta_de_prueba):
    correo, _ = cuenta_de_prueba
    pagina_login.iniciar_sesion(correo, "no-es-la-clave-123")
    pagina_login.debe_mostrar("Correo o contraseña incorrectos")
    pagina_login.debe_estar_en("/login")
