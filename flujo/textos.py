"""Textos de los correos que manda el sistema y cómo se interpreta lo que escribe el cliente."""
import re

from cotizacion import formato_moneda
from rangos import normalizar


def separar_remitente(de):
    """«Ana López <ana@correo.com>» -> ("Ana López", "ana@correo.com")."""
    m = re.match(r'^\s*"?([^"<]*?)"?\s*<([^>]+)>\s*$', str(de))
    if m:
        correo = m.group(2).strip().lower()
        return (m.group(1).strip() or correo), correo
    return str(de).strip(), str(de).strip().lower()


def texto_nuevo(cuerpo):
    """Solo lo que el cliente escribió ahora, sin lo citado de correos anteriores."""
    nuevas = []
    for linea in str(cuerpo or "").splitlines():
        if re.match(r"^\s*>", linea):
            break
        if re.match(r"^\s*(El|On)\b.*(escribi[oó]|wrote)\s*:?\s*$", linea, re.IGNORECASE):
            break
        if re.match(r"^-{2,}\s*(Mensaje original|Original Message)", linea, re.IGNORECASE):
            break
        nuevas.append(linea)
    return "\n".join(nuevas).strip()


def interpretar_respuesta(texto):
    """¿El cliente acepta o cancela? -> "CONFIRMA", "CANCELA" u "OTRO"."""
    t = normalizar(texto)
    if re.search(r"\b(cancel\w*|no\s+(lo\s+)?(confirm\w*|acept\w*|quiero|gracias)|rechaz\w*)\b", t):
        return "CANCELA"
    if re.search(r"\b(confirm\w*|acepto|aceptamos|autorizo|adelante)\b", t) or re.match(r"^\s*si\b", t):
        return "CONFIRMA"
    return "OTRO"


FORMATO_EJEMPLO = """Adjunta UN archivo PDF y escribe en el correo, por ejemplo:

  Nombre: Ana López
  Color: 1-3, 8
  Blanco y negro: 4-7, 9-12
  Acabado: Engargolado
  Copias: 2

Si solo indicas las páginas a color, las demás se cotizan en blanco y negro (y al revés)."""


def cuerpo_cotizacion(p, cotizacion, negocio):
    lineas = [f"  {l['concepto']}: {l['cantidad']} x {formato_moneda(l['unitario'])} = "
              f"{formato_moneda(l['importe'])}" for l in cotizacion["lineas"]]
    nota = [f"Nota: {p['notas']}", ""] if p.get("notas") else []
    return "\n".join([
        f"Hola {p['cliente']}:",
        "",
        f"Gracias por tu pedido. Esta es tu cotización {p['folio']} (vigente hasta el {p['vence'][:10]}):",
        "",
        f"Archivo: {p['archivo']} ({p['paginas']} páginas)",
        f"Páginas a color: {p['rangos_color']} ({p['paginas_color']})",
        f"Páginas en blanco y negro: {p['rangos_bn']} ({p['paginas_bn']})",
        f"Acabado: {p['acabado']}",
        f"Copias: {p['copias']}",
        "",
        *lineas,
        "",
        f"TOTAL: {formato_moneda(cotizacion['total'])} (IVA incluido)",
        "",
        *nota,
        "Para mandarlo a imprimir responde a este correo con la palabra CONFIRMO.",
        "Si quieres cambiar algo, envía de nuevo el PDF con las indicaciones corregidas.",
        "",
        negocio,
    ])


def cuerpo_error(nombre, errores, negocio):
    return "\n".join([
        f"Hola {nombre}:",
        "",
        "Recibimos tu correo, pero no podemos cotizarlo todavía:",
        "",
        *[f"  - {e}" for e in errores],
        "",
        FORMATO_EJEMPLO,
        "",
        negocio,
    ])


def aviso_operador(p, turno):
    return "\n".join([
        "Nuevo trabajo en la cola de impresión (el PDF va adjunto).",
        "",
        f"Turno: {turno}",
        f"Folio: {p['folio']}",
        f"Cliente: {p['cliente']} <{p['correo']}>",
        f"Archivo: {p['archivo']}",
        "",
        f"A COLOR: {p['rangos_color']} ({p['paginas_color']} págs.)",
        f"BLANCO Y NEGRO: {p['rangos_bn']} ({p['paginas_bn']} págs.)",
        f"Acabado: {p['acabado']}",
        f"Copias: {p['copias']}",
        f"Total a cobrar: {formato_moneda(float(p['total']))}",
    ])
