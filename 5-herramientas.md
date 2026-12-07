# Misión 5. Las herramientas

## 1. Comparación de 3 opciones

- **A. Python con GitHub Actions** (catálogo): un script de Python que GitHub ejecuta cada 5 minutos; lee el correo de Gmail por IMAP, cuenta páginas con `pypdf`, genera la cotización con `fpdf2` y guarda los pedidos en CSV dentro del mismo repositorio.
- **B. Google Apps Script** (catálogo, útil para el caso 18): script ligado a una hoja de Google que lee Gmail cada 5 minutos y usa Sheets, Drive y Docs.
- **C. Power Automate** con cuenta institucional (catálogo, útil para el caso 18): flujo «cuando llega un correo» en Outlook, con Excel en OneDrive.
- *Descartada antes de calificar:* Zapier, porque el plan gratis solo permite flujos de 2 pasos y aquí hay más de 10.

Calificación del 1 al 5, multiplicada por el peso.

| Criterio | Peso | A. Python + Actions | B. Apps Script | C. Power Automate |
|---|---|---|---|---|
| Cumple la restricción del caso (rangos color/B/N con precios distintos) | 3 | 5 -> 15 | 4 -> 12 | 3 -> 9 |
| Corre en la nube, sin mi computadora encendida | 3 | 4 -> 12 | 5 -> 15 | 5 -> 15 |
| Tiene el disparador que necesito (correo con PDF) | 3 | 3 -> 9 | 4 -> 12 | 5 -> 15 |
| La sabemos usar o aprender en el tiempo del proyecto | 2 | 5 -> 10 | 3 -> 6 | 3 -> 6 |
| Es gratis o su versión de prueba alcanza | 1 | 4 -> 4 | 5 -> 5 | 2 -> 2 |
| Se puede exportar y guardar en el repositorio | 1 | 5 -> 5 | 4 -> 4 | 3 -> 3 |
| **Propio del caso:** cuenta bien las páginas de cualquier PDF y no lleva HTML ni interfaz | 3 | 5 -> 15 | 3 -> 9 | 1 -> 3 |
| **Total ponderado** | | **70** | **63** | **53** |

Por qué cada calificación baja:

- **A** no tiene disparador «al llegar correo»: revisa el buzón cada 5 minutos y GitHub puede retrasar esos horarios en momentos de carga (por eso los requisitos piden la cotización en menos de 20 minutos). Necesita una contraseña de aplicación de Gmail, que se guarda en GitHub Secrets.
- **B** no trae lector de PDF: habría que contar páginas leyendo la estructura del archivo a mano, y falla con PDF comprimidos. Su forma cómoda de armar documentos usa HTML. El equipo no domina JavaScript.
- **C** no tiene conector estándar para contar páginas de un PDF (Encodian y HTTP son premium) y armar la lógica de rangos con expresiones del flujo es muy difícil de probar.

**Elegimos A (Python con GitHub Actions)**: sacó el puntaje más alto, es el lenguaje que el equipo conoce, `pypdf` cuenta las páginas de cualquier PDF y todo (código, datos y ejecuciones) vive en el mismo repositorio.

## 2. Ficha del stack

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
|---|---|---|---|---|
| Python | Lenguaje de programación | 3.12 (fijada en `.github/workflows/flujo.yml` para el runner en la nube; en pruebas locales en Windows se verificó con Python 3.15.2) | Todo el código de `/flujo` y `/pruebas` | JavaScript con Apps Script: el equipo no lo domina |
| GitHub Actions | Servicio o API | Runner `ubuntu-24.04` | Ejecuta el flujo cada 5 minutos, el reporte a las 8:00 y las pruebas con cada push | Apps Script: ver la matriz |
| pypdf | Librería | 7.1.1 (`requirements.txt`, verificada con `pip show`) | Cuenta las páginas del PDF del cliente y detecta PDF dañados | Contar `/Type /Page` a mano: falla con PDF comprimidos |
| fpdf2 | Librería | 2.9.0 (`requirements.txt`, verificada con `pip show`) | Genera la cotización en PDF sin usar HTML | ReportLab: más grande y más difícil para una tabla sencilla |
| tzdata | Librería | 2026.6 (requerida en Windows para `zoneinfo`; en Linux viene integrada en el sistema) | Provee la base de datos de zonas horarias para `ZoneInfo("America/Mexico_City")` en Windows | Hardcodear desplazamiento UTC-6: no maneja cambios horarios ni estándar IANA |
| Gmail por IMAP y SMTP | Servicio o API | IMAP4 sobre SSL (puerto 993) y SMTP sobre SSL (puerto 465) | Lee la bandeja de entrada y envía cotizaciones, errores y avisos | API de Gmail con OAuth: más pasos de configuración para el mismo resultado |
| imaplib, smtplib, email, csv, zoneinfo | Librería | Biblioteca estándar de Python (3.12 en Actions / 3.15.2 en local) | Conectarse al correo, leer adjuntos, guardar CSV y usar la hora de Ciudad de México | Paquetes externos: no hacen falta |
| unittest | Framework | Biblioteca estándar de Python | 30 pruebas automáticas en `/pruebas` | pytest: sería otra dependencia más |
| GitHub Secrets | Servicio o API | — | Guarda `GMAIL_USUARIO`, `GMAIL_CONTRASENA_APP` y `CORREO_OPERADOR` | Credenciales en texto plano: inseguro en el repositorio |
```[cite: 18]