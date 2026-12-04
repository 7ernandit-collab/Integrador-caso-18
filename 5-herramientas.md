# Misión 5. Las herramientas

## 1. Comparación de 3 opciones

- **A. Python con GitHub Actions** (catálogo): un script de Python que GitHub ejecuta cada 5 minutos; lee el correo de Gmail por IMAP, cuenta páginas con `pypdf`, genera la cotización con `fpdf2` y guarda los pedidos en CSV dentro del mismo repositorio.
- **B. Google Apps Script** (catálogo, útil para el caso 18): script ligado a una hoja de Google que lee Gmail cada 5 minutos y usa Sheets, Drive y Docs.
- **C. Power Automate** con cuenta institucional (catálogo, útil para el caso 18): flujo «cuando llega un correo» en Outlook, con Excel en OneDrive.
- *Descartada antes de calificar:* Zapier, porque el plan gratis solo permite flujos de 2 pasos y aquí hay más de 10.

Calificación del 1 al 5, multiplicada por el peso.

| Criterio | Peso | A. Python + Actions | B. Apps Script | C. Power Automate |
|---|---|---|---|---|
| Cumple la restricción del caso (rangos color/B/N con precios distintos) | 3 | 5 → 15 | 4 → 12 | 3 → 9 |
| Corre en la nube, sin mi computadora encendida | 3 | 4 → 12 | 5 → 15 | 5 → 15 |
| Tiene el disparador que necesito (correo con PDF) | 3 | 3 → 9 | 4 → 12 | 5 → 15 |
| La sabemos usar o aprender en el tiempo del proyecto | 2 | 5 → 10 | 3 → 6 | 3 → 6 |
| Es gratis o su versión de prueba alcanza | 1 | 4 → 4 | 5 → 5 | 2 → 2 |
| Se puede exportar y guardar en el repositorio | 1 | 5 → 5 | 4 → 4 | 3 → 3 |
| **Propio del caso:** cuenta bien las páginas de cualquier PDF y no lleva HTML ni interfaz | 3 | 5 → 15 | 3 → 9 | 1 → 3 |
| **Total ponderado** | | **70** | **63** | **53** |

Por qué cada calificación baja:

- **A** no tiene disparador «al llegar correo»: revisa el buzón cada 5 minutos y GitHub puede retrasar esos horarios en momentos de carga (por eso los requisitos piden la cotización en menos de 20 minutos). Necesita una contraseña de aplicación de Gmail, que se guarda en GitHub Secrets.
- **B** no trae lector de PDF: habría que contar páginas leyendo la estructura del archivo a mano, y falla con PDF comprimidos. Su forma cómoda de armar documentos usa HTML. El equipo no domina JavaScript.
- **C** no tiene conector estándar para contar páginas de un PDF (Encodian y HTTP son premium) y armar la lógica de rangos con expresiones del flujo es muy difícil de probar.

**Elegimos A (Python con GitHub Actions)**: sacó el puntaje más alto, es el lenguaje que el equipo conoce, `pypdf` cuenta las páginas de cualquier PDF y todo (código, datos y ejecuciones) vive en el mismo repositorio.

## 2. Ficha del stack

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
|---|---|---|---|---|
| Python | Lenguaje de programación | 3.12 (fijada en `.github/workflows/flujo.yml`; en el log de Actions aparece la versión completa, p. ej. 3.12.x) | Todo el código de `/flujo` y `/pruebas` | JavaScript con Apps Script: el equipo no lo domina |
| GitHub Actions | Servicio o API | Runner `ubuntu-24.04` | Ejecuta el flujo cada 5 minutos, el reporte a las 8:00 y las pruebas con cada push | Apps Script: ver la matriz |
| pypdf | Librería | 7.1.1 (`requirements.txt`) | Cuenta las páginas del PDF del cliente y detecta PDF dañados | Contar `/Type /Page` a mano: falla con PDF comprimidos |
| fpdf2 | Librería | 2.9.0 (`requirements.txt`) | Genera la cotización en PDF sin usar HTML | ReportLab: más grande y más difícil para una tabla sencilla |
| Gmail por IMAP y SMTP | Servicio o API | IMAP4 sobre SSL (puerto 993) y SMTP sobre SSL (puerto 465) | Lee la bandeja de entrada y envía cotizaciones, errores y avisos | API de Gmail con OAuth: más pasos de configuración para el mismo resultado |
| imaplib, smtplib, email, csv, zoneinfo | Librería | Las de la biblioteca estándar de Python 3.12 | Conectarse al correo, leer adjuntos, guardar CSV y usar la hora de Ciudad de México | Paquetes externos: no hacen falta |
| unittest | Framework | El de Python 3.12 | 30 pruebas automáticas en `/pruebas` | pytest: sería otra dependencia más |
| GitHub Secrets | Servicio o API | — | Guarda `GMAIL_USUARIO`, `GMAIL_CONTRASENA_APP` y `CORREO_OPERADOR` | Escribirlos en el código: prohibido y peligroso |
| CSV | Formato de datos | — | `datos/`: precios, configuración, pedidos, cola y bitácora | Google Sheets: necesitaría otra API y otra credencial |
| YAML | Formato de datos | — | Los workflows de `.github/workflows` | — |
| PDF | Formato de datos | El que mande el cliente | Entrada del pedido y salida de la cotización | — |
| Markdown + Mermaid | Formato de datos | Los que muestra GitHub | Documentación y diagramas del repositorio | Imágenes: no se ven los cambios en el historial |

> Antes de la revisión, cada quien corre `python --version` y `pip show pypdf fpdf2` en su computadora, y revisa el log de una ejecución en la pestaña *Actions*. Si algo no coincide con la tabla, se corrige la tabla y `requirements.txt`.

## 3. Decisiones de diseño

| Decisión | Opciones | Elegimos | Consecuencia |
|---|---|---|---|
| Dónde guardar pedidos, cola y precios | Google Sheets · SQLite · CSV en el repositorio | CSV en `datos/`, que el workflow guarda con un commit al final de cada ejecución | No hace falta otra cuenta ni credencial y cada cambio queda en el historial; el encargado cambia precios editando `datos/precios.csv` en GitHub. No sirve si llegan miles de pedidos al día |
| Cómo se lee y se manda el correo | API de Gmail con OAuth · IMAP/SMTP con contraseña de aplicación | IMAP/SMTP con contraseña de aplicación guardada en GitHub Secrets | Pocas líneas y sin librerías extra; la cuenta de Gmail necesita verificación en dos pasos para crear la contraseña de aplicación |
| Cómo confirma el cliente | Responder «CONFIRMO» al correo · Google Forms · liga a una página web | Responder al correo de la cotización, que lleva el folio en el asunto | No hay páginas web ni HTML (lo pide el proyecto) y el cliente no sale de su correo; hay que quitar el texto citado para no leer la cotización como respuesta |
| Cómo evitar procesar un correo dos veces | Marcar como leído · etiquetas de Gmail · guardar el Message-ID | Guardar el Message-ID en `datos/bitacora.csv` | Si alguien abre el correo en Gmail no se rompe nada, y la bitácora sirve para el reporte diario y para medir errores |
