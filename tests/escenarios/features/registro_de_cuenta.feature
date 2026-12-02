# language: es
@registro
Característica: Registro de cuenta

  El registro exige nombre, correo y una contraseña repetida, y muestra un
  solo error: el primero. Ningún escenario crea cuentas: todos se quedan en
  la validación del formulario.

  Antecedentes:
    Dado que abro la pantalla de registro

  Escenario: El formulario pide los cuatro datos
    Entonces veo el campo "Nombre completo"
    Y veo el campo "Correo electrónico"
    Y veo el campo "Contraseña"
    Y veo el campo "Confirmar contraseña"
    Y veo el botón "Crear cuenta"

  Escenario: Solo se muestra el primer error
    Cuando pulso el botón "Crear cuenta"
    Entonces veo el texto "Ingrese su nombre"
    Y no veo ningún texto que contenga "Ingrese su correo"

  Esquema del escenario: Valores límite del nombre
    Cuando escribo "<nombre>" en el campo "Nombre completo"
    Y pulso el botón "Crear cuenta"
    Entonces veo el texto "<mensaje>"

    Ejemplos:
      | nombre | mensaje                                    |
      | Pa     | El nombre debe tener al menos 3 caracteres |
      | Pab    | Ingrese su correo                          |

  Esquema del escenario: Valores límite de la contraseña nueva
    Cuando escribo "Pablo Vargas" en el campo "Nombre completo"
    Y escribo "persona@ejemplo.com" en el campo "Correo electrónico"
    Y escribo "<contrasena>" en el campo "Contraseña"
    Y escribo "otra-cosa" en el campo "Confirmar contraseña"
    Y pulso el botón "Crear cuenta"
    Entonces veo el texto "<mensaje>"

    Ejemplos:
      | contrasena | mensaje                          |
      | 12345      | Debe tener al menos 6 caracteres |
      | 123456     | Las contraseñas no coinciden     |

  Escenario: Dos contraseñas distintas no salen de la pantalla
    Cuando escribo "Pablo Vargas" en el campo "Nombre completo"
    Y escribo "persona@ejemplo.com" en el campo "Correo electrónico"
    Y escribo "secreta123" en el campo "Contraseña"
    Y escribo "secreta124" en el campo "Confirmar contraseña"
    Y pulso el botón "Crear cuenta"
    Entonces veo el texto "Las contraseñas no coinciden"
    Y sigo en la ruta "/register"
