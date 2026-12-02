from paginas.base import PaginaBase

CORREO = "Correo electrónico"
CONTRASENA = "Contraseña"


class PaginaLogin(PaginaBase):
    ruta = "/login"
    titulo = "Bienvenido de nuevo"

    def escribir_correo(self, valor: str):
        self.escribir(CORREO, valor)

    def escribir_contrasena(self, valor: str):
        self.escribir(CONTRASENA, valor)

    def pulsar_iniciar_sesion(self):
        self.pulsar("Iniciar sesión")

    def iniciar_sesion(self, correo: str, contrasena: str):
        self.escribir_correo(correo)
        self.escribir_contrasena(contrasena)
        self.pulsar_iniciar_sesion()

    def contrasena_oculta(self) -> bool:
        return self.campo(CONTRASENA).get_attribute("type") == "password"
