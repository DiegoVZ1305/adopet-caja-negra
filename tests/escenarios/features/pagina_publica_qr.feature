# language: es
@qr
Característica: Página pública de una mascota (código QR)

  El QR de cada mascota abre /p/<id>, una página que cualquiera puede ver sin
  cuenta. Un id que no existe no puede romper la página ni pedir login.

  Escenario: Un QR de una mascota que no existe avisa sin pedir login
    Dado que no he iniciado sesión
    Cuando abro la ruta "/p/00000000-0000-0000-0000-000000000000"
    Entonces veo el texto "No se pudo cargar"
    Y veo el texto "Mascota no encontrada."
    Y sigo en la ruta "/p/00000000-0000-0000-0000-000000000000"
