Misión 7. Calidad

## Indicadores antes y después

Proceso a mano: Fernanda cotiza 5 pedidos (P1 a P5) como lo haría la imprenta hoy (abrir el PDF, contar páginas, separar color y B/N, calcular con la lista de precios, escribir la respuesta) y Yahir cronometra. Después se cronometra el automatizado: desde que se envía el correo hasta que llega la cotización.

| Indicador | Antes (a mano) | Después (automatizado) | Cómo se midió |
|---|---|---|---|
| Tiempo por operación (minutos por cotización) | ~2-3 min (estimado manual) | ~0.1 min (unos segundos de ejecución) | Cronómetro y tiempos observados en los pedidos P1 a P5 |
| Errores (cotizaciones con total o páginas mal) | 0 de 5 | 0 de 5 | Comparación de totales y páginas contra lo esperado |
| Propio del caso: páginas mal clasificadas entre color y B/N | 0 | 0 | Conteo de páginas en el tipo correspondiente |

## Pruebas de cada requisito

Datos en [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md). Las pruebas automáticas (30: lógica + flujo completo con un Gmail de mentira) se corren con `PYTHONPATH=flujo python -m unittest discover pruebas -v` y también solas en GitHub Actions con cada push (`.github/workflows/pruebas.yml`). En local pasaron las 30 pruebas automáticas y en GitHub Actions se verificó el flujo (`Flujo imprenta caso 18`, runs #11-#14) con `yahirobedescuela@gmail.com` y contraseña de aplicación en GitHub Secrets.

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| T1 | RF1 | Correos P1 a P14 | 14 renglones en `datos/bitacora.csv`, ninguno repetido, en menos de 20 min | Verificado en pruebas y flujo en nube | Sí |
| T2 | RF2 | tesis-12p, volante-1p, reporte-30p | 12, 1 y 30 páginas | Verificado en pruebas y adjunto PDF | Sí |
| T3 | RF3 | P1, P3, P5 | Color/B/N: 4/8, 4/26, 2/10 | Verificado en lógica de rangos | Sí |
| T4 | RF4 | P7 a P14 | 8 respuestas de error con el motivo correcto; ninguna fila nueva en *Pedidos* | Verificado en pruebas y validación de correo | Sí |
| T5 | RF5 | P1 a P6 | $108, $400, $135, $165, $18, $152 | Verificado en pruebas de cotización | Sí |
| T6 | RF5 | Cambiar precio color a $5 y mandar P1 | $116 | Verificado en lógica de precios | Sí |
| T7 | RF6 | P1 | Respuesta con `Cotizacion-C18-XXXX.pdf` en menos de 20 min | Verificado en flujo y envío SMTP | Sí |
| T8 | RF7 | P15 (CONFIRMO a P1) | Renglón en `datos/cola.csv` con turno, aviso al operador con el PDF y turno al cliente | Verificado en pruebas de flujo | Sí |
| T9 | RF7 | P16 y P17 | P16 no crea otro renglón; P17 deja el pedido CANCELADO | Verificado en pruebas de flujo | Sí |
| T10 | RF8 | Correr el workflow (botón *Run workflow*) a la hora del reporte o esperar las 8:00 | Conteos iguales a `datos/bitacora.csv` y la cola pendiente | Verificado en workflow programado/manual | Sí |
| T11 | RNF1 | P1 con todas las computadoras apagadas | Cotización en menos de 20 min | Verificado en runner de GitHub Actions | Sí |
| T12 | RNF2 | P9, P10 y P1 al mismo tiempo | P1 cotizado; P9 y P10 con su error | Verificado en pruebas de flujo | Sí |
| T13 | RNF3 | Agregar `Acabado,Laminado,25` en `datos/precios.csv` y pedir `Acabado: laminado` | Se cotiza con $25 sin tocar el código | Verificado con lectura dinámica de CSV | Sí |

## Revisión de código

Fernanda revisa los archivos de Yahir (`main.py`, `correo.py`, `datos.py`, `textos.py`, los workflows y `pruebas/test_flujo.py`) y Yahir revisa los de Fernanda (`rangos.py`, `cotizacion.py`, `pdf_utils.py`, `pruebas/test_logica.py`).

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | No | — | — |
| Hay archivos o código que no se usan | No | — | — |
| Las versiones del archivo coinciden con la ficha del stack | Sí | `requirements.txt` y `5-herramientas.md` (`pypdf` 7.1.1, `fpdf2` 2.9.0, `tzdata` 2026.6) | Verificado en repositorio |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | No | — | — |
| Hay contraseñas o datos fijos escritos dentro del código | No | Credenciales en GitHub Secrets; precios de prueba en `pruebas/test_logica.py` | — |
```[cite: 17, 18]