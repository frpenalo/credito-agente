import re
import unittest
from datetime import date

from agente import seguimiento
from agente.base import RAIZ, cargar_base, citables, verificar_base
from agente.cartas import extraer_citas, validar_carta

BASE = cargar_base()
BUENA = "Under 15 U.S.C. § 1681i(a)(1)(A), please reinvestigate. See also 12 C.F.R. § 1022.43(e) and N.C. Gen. Stat. § 58-70-115(5)."


class BaseLegal(unittest.TestCase):
    def test_cada_texto_literal_esta_en_su_fuente(self):
        self.assertEqual(verificar_base(), [])

    def test_no_hay_cita_repetida(self):
        citas = [e["Cita"][0] for e in BASE.values()]
        self.assertEqual(len(citas), len(set(citas)))

    def test_referencias_de_documentos_y_codigo_existen(self):
        archivos = [RAIZ / "legal" / "matriz.md", RAIZ / "DISENO.md", RAIZ / "skill" / "SKILL.md",
                    RAIZ / "agente" / "plazos.py", RAIZ / "agente" / "seguimiento.py"]
        for a in archivos:
            if not a.exists():
                continue
            for ref in re.findall(r"\[((?:FCRA|FDCPA|FCBA|CROA|REGV|REGF|REGZ|NC|GUIA)-[^\]\s]+)\]", a.read_text(encoding="utf-8")):
                self.assertIn(ref, BASE, f"{a.name} nombra una entrada que no existe: {ref}")
        for entrada in seguimiento.PLAZO_POR_TIPO.values():
            if entrada:
                self.assertIn(entrada, BASE)


class Cartas(unittest.TestCase):
    def test_carta_con_citas_de_la_base_pasa(self):
        self.assertEqual(validar_carta(BUENA), [])
        self.assertEqual(len(extraer_citas(BUENA)), 3)

    def test_cita_inventada_se_rechaza(self):
        self.assertTrue(validar_carta("As required by 15 U.S.C. § 1681x(a)."))

    def test_subseccion_que_no_esta_en_la_base_se_rechaza(self):
        self.assertTrue(validar_carta("Under 15 U.S.C. § 1681i(a)(6)(B)(iii), send the documents."))

    def test_formato_suelto_se_rechaza(self):
        for texto in ("Under FCRA Section 611 you must act.", "Per 15 USC 1681i you must act.", "See § 609."):
            self.assertTrue(validar_carta(texto), texto)

    def test_limite_interno_no_es_citable(self):
        self.assertNotIn("CROA-1679b-a1", citables(BASE))
        self.assertTrue(validar_carta("You violated 15 U.S.C. § 1679b(a)(1)."))

    def test_frases_prohibidas(self):
        for texto in ("This will guarantee removal.", "I will file a lawsuit.", "I acknowledge the debt.",
                      "This will increase my score.", "My CPN is on file."):
            self.assertTrue(validar_carta(texto), texto)

    def test_robo_de_identidad_solo_en_su_carta(self):
        texto = "I am a victim of identity theft. Block it under 15 U.S.C. § 1681c-2(a)."
        self.assertTrue(validar_carta(texto, "disputa_buro"))
        self.assertEqual(validar_carta(texto, "bloqueo_robo_identidad"), [])

    def test_campos_sin_llenar_se_rechazan(self):
        self.assertTrue(validar_carta(BUENA + " {{nombre_completo}}"))

    def test_buena_voluntad_no_cita_ley(self):
        self.assertTrue(validar_carta(BUENA, "buena_voluntad"))

    def test_todas_las_plantillas_son_validas(self):
        plantillas = sorted((RAIZ / "plantillas").glob("*.md"))
        self.assertEqual(len(plantillas), 6)
        for p in plantillas:
            self.assertIn(p.stem, seguimiento.PLAZO_POR_TIPO)
            self.assertEqual(validar_carta(p.read_text(encoding="utf-8"), p.stem, permitir_marcadores=True), [], p.name)


class Seguimiento(unittest.TestCase):
    def test_vencimiento_con_recepcion_estimada(self):
        e = seguimiento.calcular({"carta": "c1", "tipo": "disputa_buro", "enviado": "2026-12-21"})
        self.assertEqual((e["recibido_para_calculo"], e["vence"], e["recepcion_es_estimada"]), ("2026-12-29", "2027-01-28", True))

    def test_reporte_anual_da_45_dias_y_cambia_el_fundamento(self):
        e = seguimiento.calcular({"carta": "c1", "tipo": "disputa_buro", "enviado": "2026-12-01", "recibido": "2026-12-04", "reporte_anual": True})
        self.assertEqual((e["vence"], e["fundamento_plazo"]), ("2027-01-18", "FCRA-1681j-a3"))

    def test_pendientes_marca_vencidos_y_omite_respondidos(self):
        a = seguimiento.calcular({"carta": "a", "tipo": "disputa_buro", "enviado": "2026-10-01", "recibido": "2026-10-05"})
        b = seguimiento.calcular({"carta": "b", "tipo": "disputa_buro", "enviado": "2026-10-01", "recibido": "2026-10-05"})
        b["respuesta"] = {"fecha": "2026-10-20", "resultado": "corregido"}
        c = seguimiento.calcular({"carta": "c", "tipo": "buena_voluntad", "enviado": "2026-10-01"})
        p = seguimiento.pendientes(date(2026, 11, 28), [a, b, c])
        self.assertEqual([(x["carta"], x["dias_restantes"]) for x in p], [("a", -24)])


if __name__ == "__main__":
    unittest.main()
