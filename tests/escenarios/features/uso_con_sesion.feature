# language: es
@sesion
Característica: Uso de la app con la cuenta de prueba (adoptante)

  Necesita ADOPET_CORREO y ADOPET_CONTRASENA en .env: sin ellos estos
  escenarios se saltan. La cuenta es la de adoptante de
  supabase/seed/usuarios_de_prueba.sql.

  Antecedentes:
    Dado que inicié sesión con la cuenta de prueba

  Escenario: El inicio muestra las secciones de un adoptante
    Entonces veo el texto "Explorar"
    Y veo el texto "Mi actividad"
    Y veo el texto "Mi cuenta"
    Y no veo ningún texto que contenga "Panel de administrador"

  Escenario: El catálogo de mascotas se abre y busca por nombre
    Cuando abro la ruta "/pets"
    Entonces veo el texto "Mascotas en adopción"
    Cuando escribo "zzzz-no-existe" en el buscador
    Entonces veo el texto "Sin resultados"

  Escenario: Cerrar sesión pide confirmación y vuelve al login
    Cuando pulso el botón "Cerrar sesión"
    Entonces veo el texto "¿Seguro que quieres salir de tu cuenta?"
    Cuando pulso el botón "Salir"
    Entonces estoy en la ruta "/login"
    Cuando abro la ruta "/home"
    Entonces estoy en la ruta "/login"
