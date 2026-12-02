"""Pasos de los escenarios (Gherkin en espanol, con pytest-bdd).

Cada frase de los .feature se une aqui con lo que hace en el navegador. Los
pasos solo usan lo que ve una persona: textos, etiquetas de campos y botones.
"""

import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, then, when

from paginas.base import ESPERA_ARRANQUE_MS, PaginaBase
from paginas.login import PaginaLogin
from paginas.registro import PaginaRegistro

# Textos entre comillas: "..." (puede ir vacio en una tabla de Ejemplos).
TEXTO = r'"(?P<{}>[^"]*)"'


def _re(plantilla: str, *nombres: str):
    return parsers.re(plantilla.format(*(TEXTO.format(n) for n in nombres)))


# --- Dado ---------------------------------------------------------------


@given("que abro la pantalla de inicio de sesión", target_fixture="pantalla")
def abrir_login(page, base_url):
    return PaginaLogin(page, base_url).abrir()


@given("que abro la pantalla de registro", target_fixture="pantalla")
def abrir_registro(page, base_url):
    return PaginaRegistro(page, base_url).abrir()


@given("que no he iniciado sesión", target_fixture="pantalla")
def sin_sesion(page, base_url):
    # Cada escenario abre un navegador limpio: no hay sesion guardada.
    return PaginaBase(page, base_url)


@given("que inicié sesión con la cuenta de prueba", target_fixture="pantalla")
def con_sesion(page, base_url, cuenta_de_prueba):
    login = PaginaLogin(page, base_url).abrir()
    login.iniciar_sesion(*cuenta_de_prueba)
    login.debe_estar_en("/home")
    return login


# --- Cuando -------------------------------------------------------------


@when(_re("escribo {} en el campo {}", "valor", "campo"))
def escribir(pantalla, valor, campo):
    # Una celda vacia en Ejemplos es "dejar el campo vacio".
    if valor:
        pantalla.escribir(campo, valor)


@when(_re("escribo {} en el buscador", "valor"))
def escribir_en_buscador(pantalla, valor):
    # El buscador no tiene etiqueta encima: se reconoce por su texto de ayuda.
    buscador = pantalla.page.get_by_role("textbox", name="Buscar por nombre...")
    buscador.click()
    expect(buscador).to_be_focused(timeout=5_000)
    pantalla.page.wait_for_timeout(250)
    buscador.press_sequentially(valor)


@when(_re("pulso el botón {}", "boton"))
def pulsar(pantalla, boton):
    pantalla.page.get_by_role("button", name=boton).first.click()


@when(_re("abro la ruta {}", "ruta"))
def abrir_ruta(pantalla, ruta):
    pantalla.page.goto(f"{pantalla.base_url}/#{ruta}")


@when("inicio sesión con la cuenta de prueba")
def iniciar_sesion(pantalla, cuenta_de_prueba):
    pantalla.iniciar_sesion(*cuenta_de_prueba)


@when(_re("inicio sesión con la cuenta de prueba y la contraseña {}", "contrasena"))
def iniciar_sesion_con_otra_clave(pantalla, cuenta_de_prueba, contrasena):
    correo, _ = cuenta_de_prueba
    pantalla.iniciar_sesion(correo, contrasena)


# --- Entonces -----------------------------------------------------------


@then(_re("veo el texto {}", "texto"))
def veo_texto(pantalla, texto):
    pantalla.debe_mostrar(texto)


@then(_re("no veo ningún texto que contenga {}", "texto"))
def no_veo_texto(pantalla, texto):
    pantalla.no_debe_mostrar(texto)


@then(_re("veo el campo {}", "campo"))
def veo_campo(pantalla, campo):
    pantalla.debe_mostrar(campo)
    expect(pantalla.campo(campo)).to_be_attached()


@then(_re("veo el botón {}", "boton"))
def veo_boton(pantalla, boton):
    expect(pantalla.page.get_by_role("button", name=boton).first).to_be_visible()


@then(_re("el campo {} oculta lo que se escribe", "campo"))
def campo_oculto(pantalla, campo):
    expect(pantalla.campo(campo)).to_have_attribute("type", "password")


@then(_re("estoy en la ruta {}", "ruta"))
@then(_re("sigo en la ruta {}", "ruta"))
def en_la_ruta(pantalla, ruta):
    pantalla.debe_estar_en(ruta, timeout_ms=ESPERA_ARRANQUE_MS)


@pytest.fixture
def pantalla():
    """Lo reemplaza el paso Dado de cada escenario (target_fixture)."""
    pytest.fail("El escenario no tiene un paso Dado que abra una pantalla.")
