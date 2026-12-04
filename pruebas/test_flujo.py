"""Prueba del flujo completo con los 18 correos de datos-prueba/correos-de-prueba.md.

Usa un Gmail de mentira (no se conecta a internet) y una copia temporal de datos/,
así que se puede correr cuantas veces se quiera.
"""
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TEMPORAL = Path(tempfile.mkdtemp())
shutil.copytree(RAIZ / "datos", TEMPORAL / "datos")
os.environ["CARPETA_PROYECTO"] = str(TEMPORAL)  # antes de importar datos

import datos  # noqa: E402
import main  # noqa: E402
from correo import Mensaje  # noqa: E402


class GmailFalso:
    usuario = "imprenta@x.com"

    def __init__(self):
        self.bandeja, self.enviados, self.contador = [], [], 0

    def nuevo(self, de, asunto, texto, pdfs=(), responde_a=None):
        self.contador += 1
        adjuntos = [(n, (RAIZ / "datos-prueba" / n).read_bytes(), "application/pdf") for n in pdfs]
        relacionados = [] if responde_a is None else [responde_a]
        m = Mensaje(f"<m{self.contador}@x.com>", de, asunto,
                    main.ahora() + timedelta(seconds=self.contador), texto, adjuntos, relacionados)
        self.bandeja.append(m)
        return m.id

    def mensajes_recientes(self, dias, excluir_ids, maximo):
        return [m for m in self.bandeja if m.id not in excluir_ids][:maximo]

    def enviar(self, para, asunto, cuerpo, adjuntos=(), responde_a=None):
        self.contador += 1
        self.enviados.append({"para": para, "asunto": asunto, "cuerpo": cuerpo, "adjuntos": list(adjuntos)})
        return f"<enviado{self.contador}@imprenta.local>"


class PruebaFlujoCompleto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = datos.leer("config")
        for f in config:
            if f["clave"] == "procesar_desde":
                f["valor"] = (datetime.now(main.ZONA) - timedelta(days=1)).isoformat()
        datos.DATOS.joinpath("config.csv").write_text(
            "clave,valor\n" + "".join(f"{f['clave']},{f['valor']}\n" for f in config), encoding="utf-8")

        g = cls.gmail = GmailFalso()
        g.nuevo("Ana <a@x.com>", "P1", "Color: 1-3, 8\nBlanco y negro: 4-7, 9-12\nAcabado: Engargolado\nCopias: 2", ["tesis-12p.pdf"])
        g.nuevo("Beto <b@x.com>", "P2", "Color: todas\nCopias: 100", ["volante-1p.pdf"])
        g.nuevo("Caro <c@x.com>", "P3", "Color: 1, 15-16, 30\nAcabado: Engrapado\nCopias: 3", ["reporte-30p.pdf"])
        g.nuevo("Dani <d@x.com>", "P4", "Color: 1-5\nB/N: 6-25\nAcabado: Empastado", ["reporte-30p.pdf"])
        g.nuevo("Eli <e@x.com>", "P5", "B/N: 1-10", ["tesis-12p.pdf"])
        g.nuevo("Fer <f@x.com>", "P6", "Color: 1-2; B/N: 3-12; Acabado: enmicado; Copias: 4", ["tesis-12p.pdf"])
        g.nuevo("Gabi <g@x.com>", "P7", "Color: 1-3\nBlanco y negro: 3-12", ["tesis-12p.pdf"])
        g.nuevo("Hugo <h@x.com>", "P8", "Color: 1-3")
        g.nuevo("Iris <i@x.com>", "P9", "Color: 1", ["danado.pdf"])
        g.nuevo("Juan <j@x.com>", "P10", "Color: 1", ["no-es-pdf.pdf"])
        g.nuevo("Karla <k@x.com>", "P11", "Color: 1, 31-35", ["reporte-30p.pdf"])
        g.nuevo("Luis <l@x.com>", "P12", "Color: 1\nAcabado: laminado dorado\nCopias: dos", ["tesis-12p.pdf"])
        g.nuevo("Mona <m@x.com>", "P13", "Hola, me lo imprimen por favor", ["tesis-12p.pdf"])
        g.nuevo("Nico <n@x.com>", "P14", "Color: 1", ["tesis-12p.pdf", "volante-1p.pdf"])
        main.revisar_correo(g, "operador@x.com")

        cotizaciones = {p["folio"]: p["id_cotizacion"] for p in datos.leer("pedidos")}
        g.nuevo("Ana <a@x.com>", "Re: Cotización C18-0001 - P1", "CONFIRMO\n\nEl jue, Imprenta escribió:\n> x")
        g.nuevo("Ana <a@x.com>", "Re: Cotización C18-0001 - P1", "confirmo de nuevo")
        g.nuevo("Beto <b@x.com>", "Re: P2", "Mejor cancelen, gracias", responde_a=cotizaciones["C18-0002"])
        g.nuevo("Caro <c@x.com>", "Re: Cotización C18-0003 - P3", "gracias!")
        main.revisar_correo(g, "operador@x.com")
        main.reporte_diario(g, "operador@x.com")

    def test_rf1_cada_correo_una_vez_en_bitacora(self):
        ids = [f["id_mensaje"] for f in datos.leer("bitacora")]
        self.assertEqual(len(ids), 18)
        self.assertEqual(len(set(ids)), 18)

    def test_rf3_rf5_totales_de_p1_a_p6(self):
        totales = [float(p["total"]) for p in datos.leer("pedidos")]
        self.assertEqual(totales, [108, 400, 135, 165, 18, 152])

    def test_rf3_paginas_color_y_bn(self):
        p = {x["folio"]: x for x in datos.leer("pedidos")}
        self.assertEqual((p["C18-0001"]["rangos_color"], p["C18-0001"]["rangos_bn"]), ("1-3, 8", "4-7, 9-12"))
        self.assertEqual((p["C18-0005"]["rangos_color"], p["C18-0005"]["rangos_bn"]), ("11-12", "1-10"))
        self.assertIn("26-30", p["C18-0004"]["notas"])

    def test_rf4_ocho_errores_sin_cotizar(self):
        errores = [f for f in datos.leer("bitacora") if f["tipo"] == "ERROR"]
        self.assertEqual(len(errores), 8)
        self.assertEqual(len(datos.leer("pedidos")), 6)

    def test_rf6_cotizacion_con_pdf(self):
        a_ana = [e for e in self.gmail.enviados if e["para"].startswith("Ana") and e["adjuntos"]]
        self.assertEqual(a_ana[0]["adjuntos"][0][0], "Cotizacion-C18-0001.pdf")
        self.assertIn("TOTAL: $108.00", a_ana[0]["cuerpo"])

    def test_rf7_cola_sin_duplicar_y_cancelacion(self):
        cola = datos.leer("cola")
        self.assertEqual([(c["turno"], c["folio"]) for c in cola], [("1", "C18-0001")])
        estados = {p["folio"]: p["estado"] for p in datos.leer("pedidos")}
        self.assertEqual((estados["C18-0001"], estados["C18-0002"], estados["C18-0003"]),
                         ("CONFIRMADO", "CANCELADO", "COTIZADO"))
        aviso = [e for e in self.gmail.enviados if e["asunto"].startswith("Cola de impresión")]
        self.assertEqual(len(aviso), 1)
        self.assertTrue(aviso[0]["adjuntos"][0][0].startswith("Turno-001_C18-0001"))

    def test_rf8_reporte_diario(self):
        reporte = self.gmail.enviados[-1]
        self.assertEqual(reporte["asunto"], "Imprenta: reporte diario")
        self.assertIn("Cotizaciones enviadas: 6", reporte["cuerpo"])
        self.assertIn("Turno 1 | C18-0001", reporte["cuerpo"])


if __name__ == "__main__":
    unittest.main()
