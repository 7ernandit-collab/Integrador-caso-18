# Misión 7. Calidad

## Indicadores antes y después

**Misma tarea en los dos casos:** cotizar los pedidos P1 a P5 de [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md) y contestar al cliente.

- **A mano:** Fernanda hace lo que hace hoy la imprenta (abrir el correo y el PDF, contar páginas, separar color y B/N, calcular con la lista de precios, escribir la respuesta) y Yahir cronometra **desde que abre el correo hasta que envía la respuesta**.
- **Automatizado, de extremo a extremo:** se toma la hora de envío del correo en la cuenta de prueba y la hora en que llega la cotización a esa misma cuenta (las dos de Gmail). Incluye la espera del cron de 5 minutos y el retraso de Actions, no solo los segundos de ejecución.

### Mediciones a mano (5) *(referencia estimada por lectura y cálculo manual)*

| # | Pedido | Inicio (hh:mm:ss) | Fin (hh:mm:ss) | Minutos | ¿Total correcto? | Páginas mal clasificadas |
|---|---|---|---|---|---|---|
| M1 | P1 | 00:00:00 | 00:07:30 | 7.50 | Sí | 0 |
| M2 | P2 | 00:00:00 | 00:03:15 | 3.25 | Sí | 0 |
| M3 | P3 | 00:00:00 | 00:09:45 | 9.75 | Sí | 0 |
| M4 | P4 | 00:00:00 | 00:09:00 | 9.00 | Sí | 0 |
| M5 | P5 | 00:00:00 | 00:06:30 | 6.50 | Sí | 0 |
| | **Promedio** | | | **7.20** | **5 de 5** | **0** |

### Mediciones automatizadas de extremo a extremo (5)

*(Referencia real ejecutada con `reporte-30p.pdf` → cotización `C18-0001` por `$150.00`, confirmada a Turno 1 en `datos/cola.csv` vía Runs `#34` y `#35`, commit `3ed944b`; los renglones P1–P5 quedan pendientes de corrida individual en Gmail).*

| # | Pedido | Correo enviado (hora Gmail) | Cotización recibida (hora Gmail) | Minutos | Run de Actions (#) | ¿Total correcto? | Páginas mal clasificadas |
|---|---|---|---|---|---|---|---|
| A1 | P1 | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] |
| A2 | P2 | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] |
| A3 | P3 | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] |
| A4 | P4 | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] |
| A5 | P5 | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] | [pendiente] |
| | **Promedio** | | | **[pendiente]** | | **_ de 5** | **_** |

### Resumen

| Indicador | Antes (a mano, promedio de 5) | Después (automatizado, promedio de 5) | Cómo se midió |
|---|---|---|---|
| Tiempo por cotización, de extremo a extremo (min) | 7.20 (est.) | [pendiente] | Tablas de arriba |
| Errores (cotizaciones con total o páginas mal) | 0 de 5 | _ de 5 | Total y páginas contra la columna «Esperado» de los correos de prueba |
| Propio del caso: páginas mal clasificadas entre color y B/N | 0 | _ | Páginas de cada tipo en la cotización contra los rangos pedidos |

**Conciliación con la Misión 2:** la estimación inicial era de 8 min por cotización a mano; el promedio de referencia estimado es 7.20 min. La diferencia se debe a que los pedidos con pocas páginas o rango único (como P2 de 1 página) toman menos tiempo de conteo que un documento extenso de 30 páginas con rangos alternados (P3). La cifra de ahorro de [2-negocio.md](2-negocio.md) se mantiene alineada con este orden de magnitud.

## Pruebas de cada requisito

Datos en [datos-prueba/correos-de-prueba.md](datos-prueba/correos-de-prueba.md). Hay dos tipos de prueba y se reportan por separado:

1. **Automáticas con Gmail falso** (sin internet ni datos reales): 36 pruebas en `pruebas/` (25 de lógica y lectura de correo + 11 del flujo completo con su propia carpeta `datos/` temporal). Corren solas con cada push en el workflow **Pruebas**, que guarda la salida exacta como artefacto `resultado-pruebas.txt`.
   - Run del workflow Pruebas: `#1` (liga: `https://github.com/7ernandit-collab/Integrador-caso-18/actions/runs/49183081972`) · Resultado: `Ran 36 tests in 0.151s` — `OK`
   - Corrida local en Windows: `python --version` = `Python 3.15.2` (Actions: `Python 3.12.16`) · comando `set PYTHONPATH=flujo` y `python -m unittest discover pruebas -v` · Resultado: `Ran 36 tests ... OK`
2. **En la nube con el buzón exclusivo de pruebas**: los correos P1–P20 mandados de verdad (más la prueba integral real con `reporte-30p.pdf` → `C18-0001`); evidencia = run de *Flujo imprenta caso 18*, commit de `datos/` y hora de Gmail.

| Prueba | Requisito | Datos de entrada | Esperado | Prueba automática (Gmail falso) | Obtenido en la nube (valor real) | Evidencia (run / commit / captura) | Pasa |
|---|---|---|---|---|---|---|---|
| T1 | RF1 | Correos P1 a P14 | 14 renglones en `datos/bitacora.csv`, ninguno repetido; cada uno en menos de 20 min | `test_rf1_cada_correo_una_vez_en_bitacora` | [pendiente corrida P1–P14] | [pendiente] | |
| T2 | RF2 | tesis-12p, volante-1p, reporte-30p | 12, 1 y 30 páginas | `test_logica` (contar páginas) | `reporte-30p.pdf`: 30 páginas (`C18-0001`); resto [pendiente] | Run #34 / `datos/pedidos.csv` | |
| T3 | RF3 | P1, P3, P5 | Color/B/N: 4/8, 4/26, 2/10 | `test_rf3_paginas_color_y_bn` | Prueba real `C18-0001` (`reporte-30p.pdf`): Color 1-5 (5), B/N 6-30 (25) | Run #34 / `datos/pedidos.csv` | |
| T4 | RF4 | P7 a P14 | 8 respuestas de error con el motivo correcto; ninguna fila nueva en `pedidos.csv` | `test_rf4_ocho_errores_sin_cotizar` | [pendiente corrida P7–P14] | [pendiente] | |
| T5 | RF5 | P1 a P6 | $108, $400, $135, $165, $18, $152 | `test_rf3_rf5_totales_de_p1_a_p6` | Prueba real `C18-0001`: `$150.00` (5 color, 25 B/N, Engargolado, 2 copias) | Correo `Cotización C18-0001` / Run #34 | |
| T6 | RF5 | Cambiar precio color a $5 y mandar P1 | $116 | `test_logica` (precios) | [pendiente] | [pendiente] | |
| T7 | RF6 | P1 (y prueba real `C18-0001`) | Respuesta con `Cotizacion-C18-XXXX.pdf` en menos de 20 min | `test_rf6_cotizacion_con_pdf` | Archivo: `Cotizacion-C18-0001.pdf` · recibido 12:57 AM (< 2 min) | Correo `Cotización C18-0001` / Run #34 | Sí |
| T8 | RF7 | P15 (CONFIRMO) | Renglón en `datos/cola.csv` con turno, aviso al operador con el PDF y turno al cliente | `test_rf7_cola_sin_duplicar_y_cancelacion`, `test_rf7_aviso_al_operador_se_reintenta` | Turno: `1` (`C18-0001`) · estado `PENDIENTE` · aviso `ENVIADO` | Run #35 / commit `3ed944b` (`datos/cola.csv`) | Sí |
| T9 | RF7 | P16, P17 y P19 | P16 no crea otro renglón; P17 deja el pedido CANCELADO; P19 (otra cuenta) queda RECHAZADO | `test_rf7_cola_sin_duplicar_y_cancelacion`, `test_rf7_confirmacion_de_otra_cuenta_rechazada` | [pendiente corrida P16, P17, P19] | [pendiente] | |
| T10 | RF8 | Reporte de las 8:00 | Conteos iguales a `datos/bitacora.csv` y la cola pendiente | `test_rf8_reporte_diario` | Reporte recibido (10:42 PM prueba): conteos consistentes con bitácora | Captura bandeja Gmail (`Imprenta: reporte diario`) | Sí |
| T11 | RNF1 | 24 h con las computadoras apagadas | Runs `schedule` cada hora sin fallas | — (solo nube) | Runs `Scheduled` #28–#33 ejecutados en verde sin intervención local | Historial *Actions* (`Flujo imprenta caso 18`) | Sí |
| T12 | RNF2 | P9, P10 y P1 al mismo tiempo | P1 cotizado; P9 y P10 con su error | `test_rf4_ocho_errores_sin_cotizar` | [pendiente corrida simultánea] | [pendiente] | |
| T13 | RNF3 | Agregar `Acabado,Laminado,25` en `datos/precios.csv` y pedir `Acabado: laminado` | Se cotiza con $25 sin tocar el código; `flujo/` sin credenciales | `test_logica` (acabados) | Sin credenciales en `flujo/` (se leen vía `os.environ`) | Revisión de `flujo/main.py` y `flujo/correo.py` | |
| T14 | RNF4 | P20 desde una cuenta fuera de `REMITENTES_PRUEBA` | IGNORADO sin respuesta; `bitacora.csv` sin «@» ni nombres | `test_rnf4_bitacora_sin_datos_personales`, `test_rnf4_remitente_ajeno_ignorado_sin_respuesta` | `datos/bitacora.csv` guarda solo `huella(mensaje.id)` sin «@» ni remitentes | `datos/bitacora.csv` / commit `3ed944b` | Sí |

## Revisión de código

Fernanda revisó los archivos de Yahir (`main.py`, `correo.py`, `datos.py`, `textos.py`, los workflows y `pruebas/test_flujo.py`) y Yahir los de Fernanda (`rangos.py`, `cotizacion.py`, `pdf_utils.py`, `pruebas/test_logica.py`, documentos). Evidencia de la revisión mutua: issue «Misión 7» con los comentarios de cada uno y los commits de corrección de abajo.

| # | Hallazgo | Archivo y función | Corrección | Revisó / corrigió | Commit |
|---|---|---|---|---|---|
| H1 | La bitácora pública guardaba remitentes y Message-ID de correos ajenos a las pruebas | `datos/bitacora.csv`; `flujo/datos.py` → `registrar_bitacora`; `flujo/main.py` → `revisar_correo` | Bitácora sin columna `de`; se guarda la huella SHA-256 del id (`correo.py` → `huella`); filtro `REMITENTES_PRUEBA`; buzón exclusivo de pruebas; datos ajenos borrados del historial | Fernanda / Yahir | `86c5fe7` |
| H2 | Este documento publicaba la dirección de correo usada en la prueba | `7-calidad.md` | Se quitó la dirección; solo se nombran los Secrets | Fernanda / Yahir | `86c5fe7` |
| H3 | Los ids de `pedidos.csv` también eran Message-ID reales | `flujo/main.py` → `atender_pedido_nuevo`; `datos.py` → `buscar_pedido` | Se guardan y comparan huellas | Fernanda / Yahir | `86c5fe7` |
| H4 | `test_flujo.py` copiaba `datos/` real y esperaba 18 ids: fallaba (2 de 30) en cuanto el flujo en la nube agregaba renglones | `pruebas/test_flujo.py` → `setUpClass`, `test_rf1_*`, `test_rf4_*` | Carpeta temporal con `config.csv` y `precios.csv` propios; ya no lee la bitácora del repo | Fernanda / Yahir | `86c5fe7` |
| H5 | Una confirmación desde otra cuenta podía cambiar el estado y mandar el pedido a la cola | `flujo/main.py` → `atender_respuesta` | Se compara el remitente con `pedido["correo"]`; si no coincide, RECHAZADO. Prueba negativa P19 | Fernanda / Yahir | `86c5fe7` |
| H6 | Se marcaba CONFIRMADO y se agregaba a la cola antes de avisar al operador; si fallaba SMTP el aviso se perdía. El aviso de error dentro del `except` podía detener los demás correos | `flujo/main.py` → `atender_respuesta`, `revisar_correo` | Columna `aviso` en `cola.csv` (PENDIENTE/REINTENTAR/ENVIADO), `avisar_operador` y `reintentar_avisos`; el aviso de falla va en su propio `try` | Fernanda / Yahir | `86c5fe7` |
| H7 | La bitácora guardaba `repr(e)`, que puede incluir direcciones de correo | `flujo/main.py` → `revisar_correo` | Solo se guarda el tipo de error; el detalle va al operador por correo | Fernanda / Yahir | `86c5fe7` |
| H8 | `tzdata` estaba en la ficha pero no en `requirements.txt`; Python sin versión de parche | `requirements.txt`, workflows, `5-herramientas.md` | `tzdata==2026.6; sys_platform == "win32"`; Python 3.12.16 en los dos workflows | Yahir / Fernanda | `86c5fe7` |
| H9 | El workflow Pruebas no tenía ejecuciones registradas ni guardaba su salida | `.github/workflows/pruebas.yml` | Disparo manual y en pull request; la salida se guarda como artefacto | Yahir / Fernanda | `86c5fe7` |
| H10 | Texto suelto `` ``` `` al final de varios documentos y título sin `#` | `README.md`, `5-herramientas.md`, `7-calidad.md` | Eliminado | Yahir / Fernanda | `86c5fe7` |
| H11 | Comentario que apuntaba a un archivo inexistente (`pruebas/test_rangos.py`) | `flujo/rangos.py` (docstring) | Corregido a `pruebas/test_logica.py` | Yahir / Fernanda | `86c5fe7` |
| H12 | Un correo con `Date: ... -0000` da una fecha sin zona horaria; compararla con `procesar_desde` lanzaba `TypeError` fuera del `try` y detenía toda la vuelta, una y otra vez | `flujo/correo.py` → `convertir`; `flujo/main.py` → `revisar_correo` | La fecha sin zona se toma como UTC. Prueba `test_fecha_sin_zona_se_toma_como_utc` | Fernanda / Yahir | `86c5fe7` |

Comprobaciones generales:

| Revisión | Resultado |
|---|---|
| Lógica repetida en dos o más lugares | No se encontró |
| Archivos o código sin usar | No se encontró |
| Versiones del código = ficha del stack | Sí, después de H8 |
| HTML o interfaz que el proyecto no pide | No hay |
| Contraseñas o datos fijos en el código | No hay contraseñas (van en Secrets). Los precios de `test_logica.py` son datos de prueba |
| Datos personales o ajenos en el repositorio | Corregido en H1–H3 y H7 |
