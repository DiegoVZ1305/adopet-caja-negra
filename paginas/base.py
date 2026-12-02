"""Acciones comunes a cualquier pantalla de Adopet vista desde el navegador.

Adopet es una app Flutter web: dibuja en un canvas, pero con la semantica
activa cada campo, boton y texto aparece tambien en el DOM. Las pruebas usan
solo lo que ve una persona: textos, botones y campos por su texto de ayuda.
"""

from playwright.sync_api import Page, expect

# Flutter web tarda en arrancar la primera vez: baja el motor de render.
ESPERA_ARRANQUE_MS = 60_000


class PaginaBase:
    ruta = "/"
    titulo = ""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def abrir(self):
        # Flutter usa rutas con '#': http://servidor:8090/#/login
        self.page.goto(f"{self.base_url}/#{self.ruta}")
        if self.titulo:
            expect(self.page.get_by_text(self.titulo, exact=True)).to_be_visible(
                timeout=ESPERA_ARRANQUE_MS
            )
        return self

    def campo(self, etiqueta: str):
        """El campo de texto que esta debajo de la etiqueta visible.

        Se busca por la etiqueta ("Correo electrónico"), como lo haria una
        persona. El texto de ayuda no sirve: Flutter lo quita del nombre del
        campo en cuanto el campo tiene texto.
        """
        return self.page.get_by_text(etiqueta, exact=True).locator("xpath=following::input[1]")

    def escribir(self, etiqueta: str, valor: str):
        """Escribe como una persona: clic en el campo y teclado.

        Flutter web tarda un instante en aceptar teclas despues del clic: sin
        la pausa se pierde la primera letra. Al final se comprueba el valor y,
        si no quedo bien, se borra y se vuelve a escribir.
        """
        campo = self.campo(etiqueta)
        for _ in range(3):
            campo.click()
            expect(campo).to_be_focused(timeout=5_000)
            self.page.wait_for_timeout(250)
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            campo.press_sequentially(valor)
            if campo.input_value() == valor:
                return
        expect(campo).to_have_value(valor)

    def pulsar(self, boton: str):
        self.page.get_by_role("button", name=boton, exact=True).click()

    def debe_mostrar(self, texto: str):
        expect(self.page.get_by_text(texto, exact=True)).to_be_visible()

    def no_debe_mostrar(self, texto: str):
        expect(self.page.get_by_text(texto)).to_have_count(0)

    def debe_estar_en(self, ruta: str, timeout_ms: int = 20_000):
        expect(self.page).to_have_url(f"{self.base_url}/#{ruta}", timeout=timeout_ms)
