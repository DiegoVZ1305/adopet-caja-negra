"""Registro de cuenta (TestRail S1: CP-009 y CP-010).

Ninguna prueba crea cuentas: todas se quedan en la validacion del formulario.
Para probar que un valor limite SE ACEPTA, se deja un error en el campo
siguiente: si aparece ese error y no el del campo probado, el valor paso.
"""

import pytest

pytestmark = pytest.mark.registro

CORREO = "persona@ejemplo.com"


def test_la_pantalla_pide_los_cuatro_datos(pagina_registro):
    for texto in ["Nombre completo", "Correo electrónico", "Contraseña", "Confirmar contraseña"]:
        pagina_registro.debe_mostrar(texto)


# Valores limite del nombre: minimo 3 caracteres.
@pytest.mark.parametrize("nombre", ["P", "Pa", "  Pa  "])
def test_cp009_nombre_muy_corto(pagina_registro, nombre):
    pagina_registro.llenar(nombre=nombre)
    pagina_registro.pulsar_crear_cuenta()
    pagina_registro.debe_mostrar("El nombre debe tener al menos 3 caracteres")


def test_nombre_de_3_caracteres_se_acepta(pagina_registro):
    pagina_registro.llenar(nombre="Pab")
    pagina_registro.pulsar_crear_cuenta()
    # Paso el nombre: el siguiente error es el del correo.
    pagina_registro.debe_mostrar("Ingrese su correo")
    pagina_registro.no_debe_mostrar("El nombre debe tener")


def test_contrasena_de_5_caracteres_se_rechaza(pagina_registro):
    pagina_registro.llenar("Pablo", CORREO, "12345", "12345")
    pagina_registro.pulsar_crear_cuenta()
    pagina_registro.debe_mostrar("Debe tener al menos 6 caracteres")


def test_contrasena_de_6_caracteres_se_acepta(pagina_registro):
    pagina_registro.llenar("Pablo", CORREO, "123456", "otra-cosa")
    pagina_registro.pulsar_crear_cuenta()
    # Paso la longitud: el siguiente error es el de la confirmacion.
    pagina_registro.debe_mostrar("Las contraseñas no coinciden")


def test_cp010_contrasenas_distintas(pagina_registro):
    pagina_registro.llenar("Pablo", CORREO, "secreta123", "secreta124")
    pagina_registro.pulsar_crear_cuenta()
    pagina_registro.debe_mostrar("Las contraseñas no coinciden")
    pagina_registro.debe_estar_en("/register")


def test_falta_la_confirmacion(pagina_registro):
    pagina_registro.llenar("Pablo", CORREO, "secreta123")
    pagina_registro.pulsar_crear_cuenta()
    pagina_registro.debe_mostrar("Repita su contraseña")
