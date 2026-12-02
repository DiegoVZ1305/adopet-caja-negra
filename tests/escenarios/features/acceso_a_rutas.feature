# language: es
@acceso
Característica: Acceso a rutas protegidas

  Escribir una ruta interna en la barra de direcciones no puede saltarse el
  login ni el rol. No importa cómo está hecho el control: solo que funciona.

  Esquema del escenario: Sin sesión, una ruta interna vuelve al login
    Dado que no he iniciado sesión
    Cuando abro la ruta "<ruta>"
    Entonces estoy en la ruta "/login"
    Y veo el texto "Bienvenido de nuevo"

    Ejemplos:
      | ruta         |
      | /home        |
      | /pets        |
      | /shelters    |
      | /admin       |
      | /manage-pets |

  @sesion
  Escenario: Un adoptante no entra a la administración
    Dado que inicié sesión con la cuenta de prueba
    Cuando abro la ruta "/admin"
    Entonces estoy en la ruta "/home"

  @sesion
  Escenario: Con sesión, el login lleva al inicio
    Dado que inicié sesión con la cuenta de prueba
    Cuando abro la ruta "/login"
    Entonces estoy en la ruta "/home"
