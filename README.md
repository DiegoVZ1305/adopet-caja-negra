# Pruebas de caja negra de Adopet

Pruebas de punta a punta (E2E) de la app web de Adopet, escritas con **pytest +
Playwright**. Este proyecto **no contiene ni importa código de Adopet**: solo
conoce la URL donde corre la app. Abre un navegador, escribe, pulsa botones y
comprueba lo que aparece en pantalla, como lo haría una persona.

Hay dos tipos de prueba, las dos de caja negra:

| Carpeta | Qué son | Herramienta |
| --- | --- | --- |
| `tests/unitarias/` | Una regla por prueba: un dato de entrada y lo que debe verse | pytest |
| `tests/escenarios/` | Escenarios en Gherkin en español (`.feature`), legibles por cualquiera | pytest-bdd |

```
 PC de pruebas                          PC servidor
┌──────────────────────────┐   URL    ┌──────────────────────────┐
│ adopet-caja-negra/       │ ───────► │ Adopet (versión web)     │
│ pytest + Playwright      │  http:// │ build/web servido por    │
│                          │  IP:8090 │ python -m http.server    │
└──────────────────────────┘          └────────────┬─────────────┘
                                                   ▼
                                       Supabase (base de datos)
```

## 1. En la PC servidor: publicar la app

Desde la carpeta del proyecto Adopet:

```powershell
flutter build web --release
cd build\web
python -m http.server 8090 --bind 0.0.0.0
```

La primera vez, abrir el puerto en el firewall (PowerShell como administrador):

```powershell
New-NetFirewallRule -DisplayName "Adopet web" -Direction Inbound -Protocol TCP -LocalPort 8090 -Action Allow
```

Con `ipconfig` se ve la IP (por ejemplo `192.168.1.20`). La app queda en
`http://192.168.1.20:8090`. Las dos PCs tienen que estar en la misma red.

> Se usa el puerto 8090 porque en la PC de Jenkins el 8080 ya está ocupado.

## 2. En la PC de pruebas: correrlas

Requisito: Python 3.10 o superior.

```powershell
.\correr.ps1 -Url http://192.168.1.20:8090
```

La primera vez crea el entorno `.venv`, instala pytest, pytest-bdd y Playwright
y baja Chromium. Al terminar deja `reportes\reporte.html` y
`reportes\cucumber.json`.

```powershell
.\correr.ps1 -Url http://192.168.1.20:8090 -Solo unitarias
.\correr.ps1 -Url http://192.168.1.20:8090 -Solo escenarios
.\correr.ps1 -Url http://192.168.1.20:8090 -Visible     # se ve el navegador
```

Sin el script:

```powershell
.\.venv\Scripts\python -m pytest --base-url http://192.168.1.20:8090
.\.venv\Scripts\python -m pytest -m escenarios      # solo los escenarios
.\.venv\Scripts\python -m pytest -m login           # solo una pantalla
.\.venv\Scripts\python -m pytest -k "particiones"   # un escenario por nombre
```

### Pruebas con sesión

Las que inician sesión (CP-001, CP-002, CP-029) se saltan si no hay cuenta de
prueba. Para activarlas, copiar `.env.example` como `.env` y completar
`ADOPET_CORREO` y `ADOPET_CONTRASENA` con la cuenta *adoptante* de
`supabase/seed/usuarios_de_prueba.sql` del proyecto Adopet. `.env` no se sube
al repositorio.

## Qué se prueba

### Unitarias (`tests/unitarias/`, 32 pruebas)

| Archivo | Pantalla | Técnica de caja negra | Casos TestRail |
| --- | --- | --- | --- |
| `test_login.py` | Inicio de sesión | Particiones de equivalencia del correo, valores límite de la contraseña | CP-001 a CP-006 |
| `test_registro.py` | Registro | Valores límite de nombre (3) y contraseña (6), confirmación | CP-009, CP-010 |
| `test_acceso.py` | Rutas protegidas | Tabla de decisión: con o sin sesión, rol | CP-029 |

### Escenarios (`tests/escenarios/`, 32 escenarios)

| Feature | Qué describe |
| --- | --- |
| `features/inicio_de_sesion.feature` | El formulario, sus errores, particiones del correo y límites de la contraseña (con `Esquema del escenario` + `Ejemplos`), mostrar u ocultar la contraseña, entrar con la cuenta de prueba |
| `features/registro_de_cuenta.feature` | Los cuatro datos, solo el primer error, límites del nombre y de la contraseña, contraseñas distintas |
| `features/acceso_a_rutas.feature` | Sin sesión cada ruta interna vuelve al login; un adoptante no entra a `/admin` |
| `features/pagina_publica_qr.feature` | La página pública del QR (`/p/<id>`) con un id que no existe avisa sin pedir login. **Necesita que Supabase responda** |
| `features/uso_con_sesion.feature` | Con la cuenta de prueba: secciones del inicio, catálogo y búsqueda, cerrar sesión (CP-007) |

Las frases de los `.feature` se conectan con el navegador en
`tests/escenarios/conftest.py` (los *pasos*). Una frase nueva necesita su paso
ahí; cambiar un valor entre comillas o una fila de `Ejemplos` no.

Los escenarios marcados con `@sesion` se saltan sin la cuenta de prueba.

Las pruebas de registro **no crean cuentas**: se quedan en la validación del
formulario. Para mostrar que un valor límite *se acepta*, dejan un error en el
campo siguiente y comprueban que aparece ese error y no el del campo probado.

## En Jenkins (job `Adopet-CajaNegra`)

El `Jenkinsfile` de este repositorio:

1. Clona Adopet (`ADOPET_REPO`, rama `ADOPET_BRANCH`) y lo compila a web.
2. Lo sirve en `http://127.0.0.1:8095` dentro del mismo paso de pruebas.
3. Corre pytest y publica **JUnit**, **Cucumber reports** y el **HTML**.
4. Apaga el servidor.

Si el parámetro `BASE_URL` tiene una URL, no compila nada y prueba esa app
(por ejemplo la que sirve otra PC). Un caso en rojo deja el build
**UNSTABLE**; si no se pudo probar (URL caída, sin Python) queda **FAILURE**.

Crear el job (una vez), con un API token de Jenkins:

```powershell
.\ci\crear-job-jenkins.ps1 -JenkinsUser <usuario> -JenkinsToken <token>
```

Para que en Jenkins también corran las pruebas con sesión, crear en
*Manage Jenkins → Credentials* una credencial **Username with password** con id
`adopet-cuenta-prueba` (correo y contraseña de la cuenta adoptante).

## Estructura

```
adopet-caja-negra/
├── conftest.py        URL, navegador y cuenta de prueba
├── pytest.ini         opciones y marcadores (login, registro, acceso, sesion)
├── correr.ps1         atajo: instala la primera vez, corre y deja el reporte
├── Jenkinsfile        pipeline del job Adopet-CajaNegra
├── ci/                job-config.xml y crear-job-jenkins.ps1
├── paginas/           Page Objects: cómo se usa cada pantalla
│   ├── base.py
│   ├── login.py
│   └── registro.py
└── tests/
    ├── unitarias/     test_login.py, test_registro.py, test_acceso.py
    └── escenarios/
        ├── features/  los .feature en español
        ├── conftest.py   los pasos (frase → acción en el navegador)
        └── test_escenarios.py
```

## Cómo hacer fallar una prueba (para demostrar que funciona)

**Unitaria:** en `tests/unitarias/test_login.py`, cambiar el mensaje esperado
de CP-005:

```python
pagina_login.debe_mostrar("Debe tener al menos 7 caracteres")
```

**Escenario:** en `tests/escenarios/features/inicio_de_sesion.feature`, cambiar
una fila de `Ejemplos`:

```gherkin
      | 12345      | Debe tener al menos 7 caracteres |
```

Al correr, ese caso sale en rojo con lo que esperaba y lo que vio en pantalla.

## Notas sobre Flutter web

Flutter dibuja la app en un canvas. Para que un navegador automatizado vea los
campos y botones, Adopet activa la *semántica* en web (`lib/main.dart`,
`SemanticsBinding.instance.ensureSemantics()`). Si se compila una versión sin
ese cambio, ninguna prueba encuentra los elementos.

Los campos se buscan por su **etiqueta visible** ("Correo electrónico") y se
escribe tecla por tecla con una pausa corta tras el clic: Flutter tarda un
instante en aceptar el teclado y, sin la pausa, se pierde la primera letra.
