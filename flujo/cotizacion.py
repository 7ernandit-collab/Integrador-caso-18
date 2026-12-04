"""Calcula el precio del pedido (RF5).

Las páginas a color y en B/N tienen precio distinto y el acabado se cobra por copia.
Los precios llegan como parámetro (vienen de datos/precios.csv): aquí no hay ninguno escrito.
"""
import re

from rangos import normalizar


def buscar_acabado(texto, precios):
    """Busca el acabado que escribió el cliente. Sin acabado escrito -> «Ninguno».

    Devuelve (acabado, error): acabado = {"nombre", "precio"} o None.
    """
    clave = normalizar(texto or "ninguno").rstrip(".")
    acabados = precios["acabados"]
    encontrado = acabados.get(clave) or acabados.get(clave.rstrip("s"))  # «engrapados»
    if encontrado:
        return encontrado, None
    opciones = ", ".join(a["nombre"] for a in acabados.values())
    return None, f"No manejamos el acabado «{texto}». Opciones: {opciones}."


def leer_copias(texto):
    """«2», «2 copias» -> 2. Sin dato -> 1. Devuelve (copias, error)."""
    if texto is None or str(texto).strip() == "":
        return 1, None
    m = re.match(r"^(\d+)\b", str(texto).strip())
    n = int(m.group(1)) if m else 0
    if not 1 <= n <= 500:
        return None, f"El número de copias «{texto}» no es válido (escribe un número del 1 al 500)."
    return n, None


def calcular_cotizacion(asignacion, acabado, copias, precios):
    """Devuelve {"lineas": [...], "total": float}."""
    lineas = [
        {"concepto": "Páginas a color", "cantidad": len(asignacion["color"]) * copias,
         "unitario": precios["color"]},
        {"concepto": "Páginas en blanco y negro", "cantidad": len(asignacion["bn"]) * copias,
         "unitario": precios["bn"]},
        {"concepto": f"Acabado: {acabado['nombre']}", "cantidad": copias,
         "unitario": acabado["precio"]},
    ]
    lineas = [l for l in lineas if l["cantidad"] > 0 and l["unitario"] > 0]
    for l in lineas:
        l["importe"] = round(l["cantidad"] * l["unitario"], 2)
    return {"lineas": lineas, "total": round(sum(l["importe"] for l in lineas), 2)}


def formato_moneda(n):
    return f"${n:,.2f}"
