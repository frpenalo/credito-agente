import unittest
from datetime import date as d

from agente import plazos as p


class DiasHabiles(unittest.TestCase):
    def test_feriados_2026(self):
        f = p.feriados_federales(2026)
        self.assertIn(d(2026, 1, 19), f)   # MLK, tercer lunes de enero
        self.assertIn(d(2026, 5, 25), f)   # Memorial Day, ultimo lunes de mayo
        self.assertIn(d(2026, 7, 3), f)    # 4 de julio cae sabado, se observa el viernes
        self.assertIn(d(2026, 11, 26), f)  # Thanksgiving, cuarto jueves
        self.assertEqual(len(f), 11)

    def test_salta_fin_de_semana_y_feriado(self):
        self.assertEqual(p.sumar_dias_habiles(d(2026, 11, 25), 4), d(2026, 12, 2))
        self.assertFalse(p.es_dia_habil(d(2026, 7, 3)))
        self.assertFalse(p.es_dia_habil(d(2026, 11, 28)))

    def test_recepcion_estimada_cruza_navidad(self):
        self.assertEqual(p.recepcion_estimada(d(2026, 12, 21)), d(2026, 12, 29))


class Reinvestigacion(unittest.TestCase):
    def test_30_dias(self):
        self.assertEqual(p.vencimiento_reinvestigacion(d(2026, 12, 1)), d(2026, 12, 31))

    def test_45_por_reporte_anual(self):
        self.assertEqual(p.vencimiento_reinvestigacion(d(2026, 12, 1), reporte_anual_gratuito=True), d(2027, 1, 15))

    def test_45_por_informacion_adicional(self):
        self.assertEqual(p.vencimiento_reinvestigacion(d(2026, 12, 1), info_adicional=True), d(2027, 1, 15))

    def test_otros_plazos(self):
        self.assertEqual(p.vencimiento_descripcion_procedimiento(d(2026, 12, 1)), d(2026, 12, 16))
        self.assertEqual(p.vencimiento_bloqueo_robo(d(2026, 11, 25)), d(2026, 12, 2))
        self.assertEqual(p.limite_validacion(d(2026, 12, 1)), d(2026, 12, 31))

    def test_error_de_facturacion(self):
        r = p.plazos_error_facturacion(d(2026, 10, 1), d(2026, 10, 20))
        self.assertEqual(r["limite_para_avisar"], d(2026, 11, 30))
        self.assertEqual(r["acuse"], d(2026, 11, 19))
        self.assertEqual(r["resolucion_maxima"], d(2027, 1, 18))


class Obsolescencia(unittest.TestCase):
    def test_coleccion_7_anios_mas_180_dias(self):
        self.assertEqual(p.fecha_obsolescencia("coleccion", d(2020, 1, 15)), d(2027, 7, 14))
        self.assertFalse(p.es_obsoleto("charge_off", d(2020, 1, 15), d(2027, 7, 13)))
        self.assertTrue(p.es_obsoleto("charge_off", d(2020, 1, 15), d(2027, 7, 14)))

    def test_pago_tardio_7_anios(self):
        self.assertEqual(p.fecha_obsolescencia("adverso", d(2019, 11, 28)), d(2026, 11, 29))
        self.assertFalse(p.es_obsoleto("adverso", d(2019, 11, 28), d(2026, 11, 28)))

    def test_bancarrota_10_anios_y_bisiesto(self):
        self.assertEqual(p.fecha_obsolescencia("bancarrota", d(2016, 2, 29)), d(2026, 3, 1))

    def test_tipo_desconocido(self):
        with self.assertRaises(ValueError):
            p.fecha_obsolescencia("otro", d(2020, 1, 1))


class PrescripcionYDemandas(unittest.TestCase):
    def test_nc(self):
        self.assertEqual(p.prescripcion_nc_estimada("contrato", d(2023, 12, 15)), (d(2026, 12, 15), "NC-1-52-1"))
        self.assertEqual(p.prescripcion_nc_estimada("venta_de_bienes", d(2023, 12, 15))[0], d(2027, 12, 15))
        self.assertEqual(p.prescripcion_nc_estimada("sentencia", d(2020, 6, 1))[0], d(2030, 6, 1))

    def test_limites_para_demandar(self):
        self.assertEqual(p.limite_demanda_fcra(d(2026, 1, 10), d(2022, 3, 1)), d(2027, 3, 1))
        self.assertEqual(p.limite_demanda_fcra(d(2026, 1, 10), d(2025, 3, 1)), d(2028, 1, 10))
        self.assertEqual(p.limite_demanda_fdcpa(d(2026, 5, 5)), d(2027, 5, 5))


if __name__ == "__main__":
    unittest.main()
