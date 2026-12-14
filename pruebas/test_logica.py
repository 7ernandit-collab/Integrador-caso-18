"""Pruebas de la lógica que no se conecta al correo: rangos (restricción), cotización, PDF,
textos y la lectura de un correo ya descargado (fecha y huella).

Se corren con:  PYTHONPATH=flujo python -m unittest discover pruebas -v
"""
import unittest
from pathlib import Path

from correo import convertir, huella
from cotizacion import buscar_acabado, calcular_cotizacion, leer_copias
from pdf_utils import contar_paginas, generar_pdf_cotizacion
from rangos import asignar_paginas, compactar_rangos, leer_instrucciones, parsear_rangos
from textos import interpretar_respuesta, separar_remitente, texto_nuevo

PDFS = Path(__file__).resolve().parent.parent / "datos-prueba"
PRECIOS = {
    "color": 4.0, "bn": 1.0,
    "acabados": {"ninguno": {"nombre": "Ninguno", "precio": 0.0},
                 "engrapado": {"nombre": "Engrapado", "precio": 3.0},
                 "engargolado": {"nombre": "Engargolado", "precio": 30.0}},
}


def asignar(cuerpo, total):
    return asignar_paginas(leer_instrucciones(cuerpo), total)


class PruebasRangos(unittest.TestCase):
    def test_rangos_simples(self):
        self.assertEqual(parsear_rangos("1-3, 8 y 10 a 12", 12)["paginas"], [1, 2, 3, 8, 10, 11, 12])

    def test_pags_y_guion_largo(self):
        self.assertEqual(parsear_rangos("págs. 2–4", 10)["paginas"], [2, 3, 4])

    def test_hasta_el_final(self):
        self.assertEqual(parsear_rangos("9-fin", 12)["paginas"], [9, 10, 11, 12])

    def test_pagina_inexistente(self):
        self.assertEqual(len(parsear_rangos("1-15", 12)["errores"]), 1)

    def test_rango_al_reves(self):
        self.assertEqual(len(parsear_rangos("5-3", 12)["errores"]), 1)

    def test_texto_que_no_es_rango(self):
        self.assertEqual(len(parsear_rangos("la portada", 12)["errores"]), 1)

    def test_restriccion_color_y_bn(self):
        r = asignar("Color: 1-3, 8\nBlanco y negro: 4-7, 9-12", 12)
        self.assertEqual((len(r["color"]), len(r["bn"]), r["errores"]), (4, 8, []))

    def test_solo_color_resto_bn(self):
        r = asignar("Color: 2, 5", 6)
        self.assertEqual((r["color"], r["bn"]), ([2, 5], [1, 3, 4, 6]))

    def test_solo_bn_resto_color(self):
        r = asignar("B/N: 1-4", 6)
        self.assertEqual((r["color"], r["bn"]), ([5, 6], [1, 2, 3, 4]))

    def test_todo_en_una_linea(self):
        r = asignar("Color: 1-2; B/N: 3-5; Acabado: engrapado", 5)
        self.assertEqual((r["color"], r["bn"]), ([1, 2], [3, 4, 5]))

    def test_pagina_en_los_dos_es_error(self):
        self.assertEqual(len(asignar("Color: 1-3\nBlanco y negro: 3-6", 6)["errores"]), 1)

    def test_sin_indicar_va_a_bn(self):
        r = asignar("Color: 1\nBlanco y negro: 2-3", 5)
        self.assertEqual((r["sin_indicar"], r["bn"]), ([4, 5], [2, 3, 4, 5]))

    def test_sin_indicaciones_es_error(self):
        self.assertEqual(len(asignar("Hola, quiero imprimir esto", 5)["errores"]), 1)

    def test_compactar(self):
        self.assertEqual(compactar_rangos([1, 2, 3, 8, 10, 11]), "1-3, 8, 10-11")


class PruebasCotizacion(unittest.TestCase):
    def test_total(self):
        r = asignar("Color: 1-3, 8\nB/N: el resto", 12)
        total = calcular_cotizacion(r, PRECIOS["acabados"]["engargolado"], 2, PRECIOS)["total"]
        self.assertEqual(total, 108)  # 8 x $4 + 16 x $1 + 2 x $30

    def test_acabado_plural(self):
        self.assertEqual(buscar_acabado("Engrapados", PRECIOS)[0]["nombre"], "Engrapado")

    def test_acabado_desconocido(self):
        self.assertIsNotNone(buscar_acabado("Laminado dorado", PRECIOS)[1])

    def test_copias(self):
        self.assertIsNotNone(leer_copias("dos")[1])
        self.assertEqual(leer_copias(None), (1, None))


class PruebasPdf(unittest.TestCase):
    def test_contar_paginas(self):
        for nombre, paginas in [("tesis-12p.pdf", 12), ("volante-1p.pdf", 1), ("reporte-30p.pdf", 30),
                                ("danado.pdf", 0), ("no-es-pdf.pdf", 0)]:
            self.assertEqual(contar_paginas((PDFS / nombre).read_bytes()), paginas, nombre)

    def test_genera_pdf_de_cotizacion(self):
        pedido = {"folio": "C18-0001", "fecha": "2026-12-04T10:00", "vence": "2026-12-11T10:00",
                  "cliente": "Ana López", "correo": "ana@x.com", "archivo": "tesis.pdf", "paginas": 12,
                  "rangos_color": "1-3, 8", "paginas_color": 4, "rangos_bn": "4-7, 9-12", "paginas_bn": 8,
                  "acabado": "Engargolado", "copias": 2, "notas": ""}
        r = asignar("Color: 1-3, 8", 12)
        pdf = generar_pdf_cotizacion(pedido, calcular_cotizacion(r, PRECIOS["acabados"]["engargolado"], 2, PRECIOS),
                                     "Imprenta de prueba")
        self.assertEqual(contar_paginas(pdf), 1)


class PruebasTextos(unittest.TestCase):
    def test_quita_texto_citado(self):
        self.assertEqual(texto_nuevo("CONFIRMO\n\nEl jue, 3 dic 2026 a las 10:00, Imprenta escribió:\n> Color: 1-3"),
                         "CONFIRMO")

    def test_confirmar_y_cancelar(self):
        self.assertEqual(interpretar_respuesta("Sí, confirmo"), "CONFIRMA")
        self.assertEqual(interpretar_respuesta("mejor cancelen"), "CANCELA")
        self.assertEqual(interpretar_respuesta("No lo confirmo todavía"), "CANCELA")
        self.assertEqual(interpretar_respuesta("gracias"), "OTRO")

    def test_remitente(self):
        self.assertEqual(separar_remitente("Ana López <Ana@X.com>"), ("Ana López", "ana@x.com"))


class PruebasCorreo(unittest.TestCase):
    def test_fecha_sin_zona_se_toma_como_utc(self):
        # H12: «-0000» daba una fecha sin zona y la comparación con procesar_desde fallaba.
        crudo = (b"From: Ana <ana@x.com>\r\nSubject: P1\r\nMessage-ID: <m1@x.com>\r\n"
                 b"Date: Thu, 10 Dec 2026 16:00:00 -0000\r\n\r\nColor: 1-3\r\n")
        fecha = convertir(crudo).fecha
        self.assertIsNotNone(fecha.tzinfo)
        self.assertEqual(fecha.utcoffset().total_seconds(), 0)

    def test_huella_no_expone_el_id(self):
        h = huella("<m1@x.com>")
        self.assertEqual(len(h), 16)
        self.assertNotIn("@", h)
        self.assertEqual(h, huella(" <m1@x.com> "))


if __name__ == "__main__":
    unittest.main()
