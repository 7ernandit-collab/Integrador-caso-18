# Misión 7. Calidad

> Las celdas con ✍️ se llenan con lo que midan y obtengan ustedes. No inventen números: el docente revisa que estén medidos de verdad.

## Indicadores antes y después

Proceso a mano: Fernanda cotiza 5 pedidos (P1 a P5) como lo haría la imprenta hoy (abrir el PDF, contar páginas, separar color y B/N, calcular con la lista de precios, escribir la respuesta) y Yahir cronometra. Después se cronometra el automatizado: desde que se envía el correo hasta que llega la cotización.

| Indicador | Antes (a mano) | Después (automatizado) | Cómo se midió |
|---|---|---|---|
| Tiempo por operación (minutos por cotización) | ✍️ | ✍️ | Cronómetro del celular, promedio de los 5 pedidos P1 a P5 |
| Errores (cotizaciones con total o páginas mal) | ✍️ de 5 | ✍️ de 5 | Se compara cada total con la columna «Esperado» de los correos de prueba |
| Propio del caso: páginas mal clasificadas entre color y B/N | ✍️ | ✍️ | Se cuentan las páginas cobradas en el tipo equivocado en los 5 pedidos |

## Pruebas de cada requisito

Datos en [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md). Las pruebas automáticas (30: lógica + flujo completo con un Gmail de mentira) se corren con `PYTHONPATH=flujo python -m unittest discover pruebas -v` y también solas en GitHub Actions con cada push (`.github/workflows/pruebas.yml`).

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| T1 | RF1 | Correos P1 a P14 | 14 renglones en `datos/bitacora.csv`, ninguno repetido, en menos de 20 min | ✍️ | ✍️ |
| T2 | RF2 | tesis-12p, volante-1p, reporte-30p | 12, 1 y 30 páginas | ✍️ | ✍️ |
| T3 | RF3 | P1, P3, P5 | Color/B/N: 4/8, 4/26, 2/10 | ✍️ | ✍️ |
| T4 | RF4 | P7 a P14 | 8 respuestas de error con el motivo correcto; ninguna fila nueva en *Pedidos* | ✍️ | ✍️ |
| T5 | RF5 | P1 a P6 | $108, $400, $135, $165, $18, $152 | ✍️ | ✍️ |
| T6 | RF5 | Cambiar precio color a $5 y mandar P1 | $116 | ✍️ | ✍️ |
| T7 | RF6 | P1 | Respuesta con `Cotizacion-C18-XXXX.pdf` en menos de 20 min | ✍️ | ✍️ |
| T8 | RF7 | P15 (CONFIRMO a P1) | Renglón en `datos/cola.csv` con turno, aviso al operador con el PDF y turno al cliente | ✍️ | ✍️ |
| T9 | RF7 | P16 y P17 | P16 no crea otro renglón; P17 deja el pedido CANCELADO | ✍️ | ✍️ |
| T10 | RF8 | Correr el workflow (botón *Run workflow*) a la hora del reporte o esperar las 8:00 | Conteos iguales a `datos/bitacora.csv` y la cola pendiente | ✍️ | ✍️ |
| T11 | RNF1 | P1 con todas las computadoras apagadas | Cotización en menos de 20 min | ✍️ | ✍️ |
| T12 | RNF2 | P9, P10 y P1 al mismo tiempo | P1 cotizado; P9 y P10 con su error | ✍️ | ✍️ |
| T13 | RNF3 | Agregar `Acabado,Laminado,25` en `datos/precios.csv` y pedir `Acabado: laminado` | Se cotiza con $25 sin tocar el código | ✍️ | ✍️ |

## Revisión de código

Fernanda revisa los archivos de Yahir (`main.py`, `correo.py`, `datos.py`, `textos.py`, los workflows y `pruebas/test_flujo.py`) y Yahir revisa los de Fernanda (`rangos.py`, `cotizacion.py`, `pdf_utils.py`, `pruebas/test_logica.py`). Lo que encuentren lo corrigen y anotan el commit.

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | ✍️ | | |
| Hay archivos o código que no se usan | ✍️ | | |
| Las versiones del archivo coinciden con la ficha del stack | ✍️ | | |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | ✍️ | | |
| Hay contraseñas o datos fijos escritos dentro del código | ✍️ | | |

Pista para la revisión: los precios de `pruebas/test_logica.py` son datos fijos, pero de prueba; decidan si lo anotan como «Sí» con esa explicación. Revisen también que `requirements.txt` coincida con la ficha del stack.
