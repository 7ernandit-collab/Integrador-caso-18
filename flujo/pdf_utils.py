"""1) Cuenta las páginas del PDF que manda el cliente (RF2), con pypdf.
2) Genera la cotización en PDF (RF6), con fpdf2.
"""
import io
import logging

from fpdf import FPDF
from pypdf import PdfReader

from cotizacion import formato_moneda

# pypdf escribe avisos por cada PDF dañado; el flujo ya los maneja como error del cliente.
logging.getLogger("pypdf").setLevel(logging.ERROR)


def contar_paginas(contenido):
    """Recibe los bytes del PDF. Devuelve el número de páginas, o 0 si está dañado o no es PDF."""
    try:
        return len(PdfReader(io.BytesIO(contenido)).pages)
    except Exception:  # pypdf lanza varios tipos de error con archivos dañados
        return 0


def _latin1(texto):
    """Las fuentes básicas del PDF solo tienen letras latinas (sí tienen acentos y ñ)."""
    return str(texto).encode("latin-1", "replace").decode("latin-1")


def generar_pdf_cotizacion(pedido, cotizacion, nombre_negocio):
    """Devuelve los bytes del PDF de la cotización."""
    pdf = FPDF(format="letter")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, _latin1(nombre_negocio), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 9, _latin1(f"Cotización {pedido['folio']}"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", size=11)
    for linea in (
        f"Fecha: {pedido['fecha'][:10]}    Vigente hasta: {pedido['vence'][:10]}",
        f"Cliente: {pedido['cliente']} <{pedido['correo']}>",
        f"Archivo: {pedido['archivo']} ({pedido['paginas']} páginas)",
        f"Páginas a color: {pedido['rangos_color']}  ({pedido['paginas_color']})",
        f"Páginas en blanco y negro: {pedido['rangos_bn']}  ({pedido['paginas_bn']})",
        f"Acabado: {pedido['acabado']}    Copias: {pedido['copias']}",
    ):
        pdf.cell(0, 7, _latin1(linea), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    with pdf.table(col_widths=(80, 30, 40, 40), text_align=("LEFT", "RIGHT", "RIGHT", "RIGHT")) as tabla:
        for fila in [("Concepto", "Cantidad", "Precio unitario", "Importe")] + [
            (l["concepto"], str(l["cantidad"]), formato_moneda(l["unitario"]), formato_moneda(l["importe"]))
            for l in cotizacion["lineas"]
        ] + [("Total (IVA incluido)", "", "", formato_moneda(cotizacion["total"]))]:
            renglon = tabla.row()
            for celda in fila:
                renglon.cell(_latin1(celda))

    pdf.ln(4)
    if pedido.get("notas"):
        pdf.set_font("Helvetica", "I", 10)
        pdf.multi_cell(0, 6, _latin1("Nota: " + pedido["notas"]), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 6, _latin1("Para mandarlo a imprimir, responde al correo con la palabra CONFIRMO."))
    return bytes(pdf.output())
