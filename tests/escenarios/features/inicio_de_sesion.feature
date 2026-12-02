# language: es
@login
Característica: Inicio de sesión

  Quien ya tiene cuenta entra con correo y contraseña. Se prueba desde el
  navegador, contra la URL de la app: solo cuenta lo que se ve en pantalla.

  Antecedentes:
    Dado que abro la pantalla de inicio de sesión

  Escenario: El formulario pide correo y contraseña
    Entonces veo el texto "Bienvenido de nuevo"
    Y veo el campo "Correo electrónico"
    Y veo el campo "Contraseña"
    Y veo el botón "Iniciar sesión"

  Escenario: No se ofrece recuperar la contraseña
    Entonces no veo ningún texto que contenga "Olvidaste"

  Escenario: Un formulario vacío reclama el correo
    Cuando pulso el botón "Iniciar sesión"
    Entonces veo el texto "Ingrese su correo"
    Y sigo en la ruta "/login"

  Esquema del escenario: Particiones de equivalencia del correo
    Cuando escribo "<correo>" en el campo "Correo electrónico"
    Y escribo "secreta123" en el campo "Contraseña"
    Y pulso el botón "Iniciar sesión"
    Entonces veo el texto "<mensaje>"
    Y sigo en la ruta "/login"

    Ejemplos:
      | correo                 | mensaje                      |
      |                        | Ingrese su correo            |
      | pablo                  | Correo electrónico no válido |
      | pablo@correo           | Correo electrónico no válido |
      | con espacio@correo.com | Correo electrónico no válido |

  Esquema del escenario: Valores límite de la contraseña
    Cuando escribo "persona@ejemplo.com" en el campo "Correo electrónico"
    Y escribo "<contrasena>" en el campo "Contraseña"
    Y pulso el botón "Iniciar sesión"
    Entonces veo el texto "<mensaje>"

    Ejemplos:
      | contrasena | mensaje                          |
      |            | Ingrese su contraseña            |
      | 1          | Debe tener al menos 6 caracteres |
      | 12345      | Debe tener al menos 6 caracteres |

  Escenario: La contraseña se escribe oculta y se puede revelar
    Cuando escribo "secreta123" en el campo "Contraseña"
    Entonces el campo "Contraseña" oculta lo que se escribe
    Cuando pulso el botón "Mostrar"
    Entonces veo el botón "Ocultar"
    Cuando pulso el botón "Ocultar"
    Entonces veo el botón "Mostrar"

  Escenario: Desde el login se llega al registro
    Cuando pulso el botón "Regístrate"
    Entonces veo el texto "Únete a la comunidad AdoPet"

  @sesion
  Escenario: Iniciar sesión con la cuenta de prueba
    Cuando inicio sesión con la cuenta de prueba
    Entonces estoy en la ruta "/home"

  @sesion
  Escenario: Una contraseña equivocada no deja entrar
    Cuando inicio sesión con la cuenta de prueba y la contraseña "no-es-la-clave-123"
    Entonces veo el texto "Correo o contraseña incorrectos"
    Y sigo en la ruta "/login"
