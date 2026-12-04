"""Lectura y escritura de los archivos CSV de la carpeta datos/.

El servidor de GitHub Actions se borra al terminar cada ejecución, así que
el workflow hace commit de datos/ y archivos/ al final (ver .github/workflows).

config.csv    clave,valor            nombre del negocio, vigencia, folio...
precios.csv   tipo,nombre,precio     página color / B/N y acabados
pedidos.csv   un renglón por cotización enviada
cola.csv      un renglón por pedido confirmado (cola de impresión)
bitacora.csv  un renglón por correo atendido (evita procesarlo dos veces)
"""
import csv
import os
from pathlib import Path

from rangos import normalizar

RAIZ = Path(os.environ.get("CARPETA_PROYECTO", Path(__file__).resolve().parent.parent))
DATOS = RAIZ / "datos"
ARCHIVOS = RAIZ / "archivos" / "pedidos"

COLUMNAS = {
    "pedidos": ["folio", "fecha", "cliente", "correo", "archivo", "paginas", "paginas_color",
                "rangos_color", "paginas_bn", "rangos_bn", "acabado", "copias", "total",
                "estado", "vence", "id_mensaje", "id_cotizacion", "notas"],
    "cola": ["turno", "folio", "confirmado", "cliente", "correo", "archivo", "rangos_color",
             "rangos_bn", "acabado", "copias", "total", "estado"],
    "bitacora": ["fecha", "id_mensaje", "de", "tipo", "resultado"],
}

COTIZADO, CONFIRMADO, CANCELADO, VENCIDO = "COTIZADO", "CONFIRMADO", "CANCELADO", "VENCIDO"


def leer(nombre):
    ruta = DATOS / f"{nombre}.csv"
    if not ruta.exists():
        return []
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def escribir(nombre, filas):
    """Reescribe el archivo completo (se usa para cambiar el estado de un pedido)."""
    DATOS.mkdir(parents=True, exist_ok=True)
    with open(DATOS / f"{nombre}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS[nombre])
        w.writeheader()
        w.writerows(filas)


def agregar(nombre, fila):
    filas = leer(nombre)
    filas.append({c: fila.get(c, "") for c in COLUMNAS[nombre]})
    escribir(nombre, filas)


def leer_config():
    return {f["clave"]: f["valor"] for f in leer("config")}


def leer_precios():
    """-> {"color": float, "bn": float, "acabados": {nombre_normalizado: {"nombre", "precio"}}}"""
    precios = {"color": None, "bn": None, "acabados": {}}
    for f in leer("precios"):
        tipo, nombre, precio = normalizar(f["tipo"]), f["nombre"].strip(), float(f["precio"])
        if tipo == "pagina" and normalizar(nombre) == "color":
            precios["color"] = precio
        elif tipo == "pagina":
            precios["bn"] = precio
        elif tipo == "acabado":
            precios["acabados"][normalizar(nombre)] = {"nombre": nombre, "precio": precio}
    if precios["color"] is None or precios["bn"] is None:
        raise ValueError("Faltan los precios de página a color o en B/N en datos/precios.csv")
    return precios


def ids_procesados():
    return {f["id_mensaje"] for f in leer("bitacora")}


def registrar_bitacora(fecha, mensaje, tipo, resultado):
    agregar("bitacora", {"fecha": fecha, "id_mensaje": mensaje.id, "de": mensaje.de,
                         "tipo": tipo, "resultado": resultado})


def siguiente_folio(prefijo):
    return f"{prefijo}-{len(leer('pedidos')) + 1:04d}"


def buscar_pedido(folio=None, ids_relacionados=()):
    """Por folio, o por los ids de correo a los que responde el cliente. Devuelve el más reciente."""
    for p in reversed(leer("pedidos")):
        if folio and p["folio"].upper() == folio.upper():
            return p
        if not folio and ({p["id_mensaje"], p["id_cotizacion"]} & set(ids_relacionados)):
            return p
    return None


def cambiar_estado(folio, estado):
    filas = leer("pedidos")
    for p in filas:
        if p["folio"] == folio:
            p["estado"] = estado
    escribir("pedidos", filas)


def agregar_a_cola(pedido, fecha):
    """Agrega el pedido a la cola de impresión y devuelve su turno."""
    turno = len(leer("cola")) + 1
    agregar("cola", {**pedido, "turno": turno, "confirmado": fecha, "estado": "PENDIENTE"})
    return turno


def guardar_pdf_cliente(folio, contenido):
    ARCHIVOS.mkdir(parents=True, exist_ok=True)
    ruta = ARCHIVOS / f"{folio}.pdf"
    ruta.write_bytes(contenido)
    return ruta
