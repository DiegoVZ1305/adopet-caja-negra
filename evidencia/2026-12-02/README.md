# Corrida del 2026-12-02

App: build web de Adopet (rama `semantica-web-caja-negra`) servida en
`http://localhost:8090` con `python -m http.server`.

```
pytest --base-url http://localhost:8090 --screenshot=on
1 failed, 53 passed, 10 skipped
```

| Resultado | Cantidad | Detalle |
| --- | --- | --- |
| Pasan | 53 | Login, registro y rutas protegidas (unitarias y escenarios) |
| Se saltan | 10 | Necesitan la cuenta de prueba en `.env` (`@sesion`) |
| Fallan | 1 | Página pública del QR: Supabase no responde |

## Hallazgos

1. **El backend no responde.** El dominio del proyecto de Supabase
   (`qgvojcmlnxmgpdwymjql.supabase.co`) no existe en el DNS ese día. La página
   pública del QR muestra "No se pudo cargar". Lo más probable es que el
   proyecto esté pausado por inactividad (plan gratuito). Ver
   `capturas/qr-falla-supabase-sin-dns.png`.
2. **El error técnico llega al usuario.** En esa misma pantalla se muestra el
   mensaje crudo (`ClientException: Failed to fetch, uri=https://...`) en vez
   de un texto para personas.
3. **El enlace "Regístrate" no cambia la URL.** El registro se abre encima del
   login y la barra sigue en `#/login`: no se puede compartir ni recargar.

## Archivos

- `junit.xml`, `cucumber.json`: resultados de la corrida.
- `capturas/`: pantallas de casos representativos.
- `reporte.html` (no versionado, 13.8 MB con todas las capturas): se genera
  igual con `.\correr.ps1`.
