import unittest
from pathlib import Path

from app.parser import Ciudad, ErrorEntrada, Instancia, parsear_entrada


EJEMPLOS = Path(__file__).resolve().parents[1] / "docs" / "experimentos" / "ejemplos"


class PruebasParser(unittest.TestCase):
    def comprobar_error(self, texto, *fragmentos):
        with self.assertRaises(ErrorEntrada) as captura:
            parsear_entrada(texto)

        errores = captura.exception.errores
        self.assertEqual(len(errores), len(fragmentos))
        for error, fragmento in zip(errores, fragmentos):
            self.assertRegex(error, r"^Línea \d+: ")
            self.assertIn(fragmento, error)
        self.assertEqual(str(captura.exception), "\n".join(errores))
        return errores

    def test_ejemplo_valle_12(self):
        instancia = parsear_entrada((EJEMPLOS / "valle-12.txt").read_text(encoding="utf-8"))
        self.assertEqual(instancia, Instancia(12, (
            Ciudad("Palmira", 2, 3), Ciudad("Cali", 10, 2), Ciudad("Buga", 11, 0),
            Ciudad("Tulua", 0, 3), Ciudad("RioFrio", 1, 2),
        )))
        self.assertEqual(instancia.m, 5)

    def test_ejemplo_valle_10(self):
        instancia = parsear_entrada((EJEMPLOS / "valle-10.txt").read_text(encoding="utf-8"))
        self.assertEqual(instancia, Instancia(10, (
            Ciudad("La Unión", 1, 9), Ciudad("Cali", 3, 9),
            Ciudad("Tuluá", 2, 7), Ciudad("San Pedro", 1, 4),
        )))
        self.assertEqual(instancia.m, 4)

    def test_nombre_con_espacios_y_tildes(self):
        instancia = parsear_entrada("9\n1\nSan José de la Montaña 5 4")
        self.assertEqual(instancia.ciudades, (Ciudad("San José de la Montaña", 5, 4),))

    def test_nombre_con_palabra_numerica(self):
        instancia = parsear_entrada("9\n1\nComuna 13 5 4")
        self.assertEqual(instancia.ciudades, (Ciudad("Comuna 13", 5, 4),))

    def test_espacios_y_tabulaciones_extra(self):
        instancia = parsear_entrada("  2\t\n\t1  \n\tLa \t Unión  \t0  2\t")
        self.assertEqual(instancia, Instancia(2, (Ciudad("La Unión", 0, 2),)))

    def test_crlf(self):
        instancia = parsear_entrada("2\r\n1\r\nCali 0 1\r\n")
        self.assertEqual(instancia.ciudades, (Ciudad("Cali", 0, 1),))

    def test_lineas_vacias_al_final(self):
        instancia = parsear_entrada("2\n1\nCali 0 1\n\n \t\n")
        self.assertEqual(instancia.m, 1)

    def test_n_minimo_y_coordenadas_en_los_bordes(self):
        instancia = parsear_entrada("1\n2\nCali 0 1\nBuga 1 0")
        self.assertEqual(instancia, Instancia(1, (Ciudad("Cali", 0, 1), Ciudad("Buga", 1, 0))))

    def test_cuadricula_totalmente_ocupada(self):
        instancia = parsear_entrada("1\n4\nA 0 0\nB 0 1\nC 1 0\nD 1 1")
        self.assertEqual(instancia.m, 4)

    def test_texto_vacio(self):
        self.comprobar_error("", "Línea 1: la entrada está vacía")

    def test_texto_solo_con_espacios(self):
        self.comprobar_error(" \r\n\t", "Línea 1: la entrada está vacía")

    def test_n_faltante(self):
        self.comprobar_error("\n1\nCali 0 1", "Línea 1: falta indicar N")

    def test_m_faltante(self):
        self.comprobar_error("2", "Línea 2: falta indicar M")

    def test_m_vacio_en_medio(self):
        self.comprobar_error("2\n\t\nCali 0 1", "Línea 2: falta indicar M")

    def test_n_no_entero(self):
        self.comprobar_error("2.5\n1\nCali 0 1", "N (tamaño del valle) debe ser un entero")

    def test_n_cero(self):
        self.comprobar_error("0\n1\nCali 0 0", "mayor o igual a 1")

    def test_n_negativo(self):
        self.comprobar_error("-2\n1\nCali 0 0", "mayor o igual a 1")

    def test_m_no_entero(self):
        self.comprobar_error("2\nuno\nCali 0 1", "M (número de ciudades) debe ser un entero")

    def test_m_cero(self):
        self.comprobar_error("2\n0", "mayor o igual a 1")

    def test_m_negativo(self):
        self.comprobar_error("2\n-1", "mayor o igual a 1")

    def test_faltan_ciudades(self):
        self.comprobar_error("2\n2\nCali 0 1", "debía ser 2, pero hay 1")

    def test_sobran_ciudades(self):
        self.comprobar_error("2\n1\nCali 0 1\nBuga 1 0", "debía ser 1, pero hay 2")

    def test_linea_vacia_entre_ciudades(self):
        self.comprobar_error("2\n3\nCali 0 1\n \t\nBuga 1 0", "Línea 4: la línea de ciudad está vacía")

    def test_ciudad_con_menos_de_tres_palabras(self):
        self.comprobar_error("2\n1\nCali 0", "Línea 3: indica el nombre de la ciudad")

    def test_coordenada_x_no_entera(self):
        self.comprobar_error("2\n1\nCali este 1", 'la coordenada X de "Cali" debe ser un entero')

    def test_coordenada_y_no_entera(self):
        self.comprobar_error("2\n1\nCali 1 0.5", 'la coordenada Y de "Cali" debe ser un entero')

    def test_coordenada_x_superior_a_n(self):
        self.comprobar_error("12\n1\nCali 15 1", 'la coordenada X de "Cali" es 15, pero debe estar entre 0 y 12.')

    def test_coordenada_y_negativa(self):
        self.comprobar_error("2\n1\nCali 1 -1", 'la coordenada Y de "Cali" es -1, pero debe estar entre 0 y 2.')

    def test_nombre_duplicado_con_mayusculas_y_espacios(self):
        self.comprobar_error(
            "2\n2\nLa Unión 0 1\n  LA\t  UNIÓN 1 0 ",
            'Línea 4: el nombre "LA UNIÓN" ya aparece en la línea 3',
        )

    def test_posicion_duplicada(self):
        self.comprobar_error(
            "2\n2\nCali 1 0\nBuga +1 00",
            'Línea 4: "Buga" y "Cali" (línea 3) comparten la posición (1, 0)',
        )

    def test_reune_errores_en_encabezados_y_ciudades(self):
        self.comprobar_error(
            "no\n0\nCali oeste sur\n\nBuga -1 0\nCali 2 1\nPalmira -1 0",
            "Línea 1: N", "Línea 2: M", "Línea 3: la coordenada X",
            "Línea 3: la coordenada Y", "Línea 4: la línea de ciudad está vacía",
            "Línea 5: la coordenada X", 'Línea 6: el nombre "Cali" ya aparece en la línea 3',
            "Línea 7: la coordenada X", 'Línea 7: "Palmira" y "Buga"',
        )

    def test_valida_las_ciudades_adicionales(self):
        self.comprobar_error(
            "2\n1\nCali 0 1\nBuga 3 5",
            "Línea 2: la cantidad de líneas", "Línea 4: la coordenada X", "Línea 4: la coordenada Y",
        )
