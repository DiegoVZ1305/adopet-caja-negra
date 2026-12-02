from paginas.base import PaginaBase


class PaginaRegistro(PaginaBase):
    ruta = "/register"
    titulo = "Únete a la comunidad AdoPet"

    def llenar(self, nombre="", correo="", contrasena="", confirmacion=""):
        if nombre:
            self.escribir("Nombre completo", nombre)
        if correo:
            self.escribir("Correo electrónico", correo)
        if contrasena:
            self.escribir("Contraseña", contrasena)
        if confirmacion:
            self.escribir("Confirmar contraseña", confirmacion)

    def pulsar_crear_cuenta(self):
        self.pulsar("Crear cuenta")
