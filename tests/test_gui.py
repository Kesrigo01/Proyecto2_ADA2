"""Pruebas de la interfaz con dobles de parsear/generar (no usa el parser real)."""

import unittest
from dataclasses import dataclass

try:
    import tkinter as tk
except ImportError:  # pragma: no cover — Python sin Tk
    tk = None

from app import gui


@dataclass(frozen=True)
class CiudadFalsa:
    nombre: str
    x: int
    y: int


@dataclass(frozen=True)
class InstanciaFalsa:
    n: int
    ciudades: tuple

    @property
    def m(self) -> int:
        return len(self.ciudades)


class ErrorFalso(Exception):
    def __init__(self, errores):
        super().__init__("\n".join(errores))
        self.errores = errores


INSTANCIA = InstanciaFalsa(12, (CiudadFalsa("Palmira", 2, 3), CiudadFalsa("La Unión", 1, 9)))
ERRORES = ["Línea 1: N debe ser un entero.", "Línea 4: faltan coordenadas."]
CODIGO = "% código de prueba\nint: n = 12;\n"


def parsear_falso(texto: str):
    if texto.startswith("MAL"):
        raise ErrorFalso(list(ERRORES))
    return INSTANCIA


def generar_falso(instancia) -> str:
    assert instancia is INSTANCIA
    return CODIGO


class PruebasGui(unittest.TestCase):
    def setUp(self):
        if tk is None:
            self.skipTest("tkinter no está disponible")
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"no hay display disponible: {exc}")
        self.root.withdraw()
        self.app = gui.AppConcierto(self.root, parsear_falso, generar_falso)

    def tearDown(self):
        self.root.destroy()

    def _salida(self) -> str:
        return self.app.salida.get("1.0", "end-1c")

    def _filas(self):
        return [self.app.tabla.item(i, "values") for i in self.app.tabla.get_children()]

    def test_ejemplo_precargado(self):
        self.assertEqual(self.app.texto_entrada(), gui.EJEMPLO)

    def test_flujo_valido_llena_tabla_y_salida(self):
        self.app.cargar_texto("12\n2\nPalmira 2 3\nLa Unión 1 9\n")
        self.app.solucionar()
        self.assertEqual(self._salida(), CODIGO)
        self.assertEqual(self.app.lbl_n.cget("text"), "12")
        self.assertEqual(self.app.lbl_m.cget("text"), "2")
        filas = self._filas()
        self.assertEqual(len(filas), 2)
        self.assertEqual([str(v) for v in filas[1]], ["2", "La Unión", "1", "9"])
        self.assertFalse(self.app.marco_errores.winfo_ismapped()
                         or self.app.marco_errores.grid_info())
        self.assertEqual(str(self.app.btn_copiar.cget("state")), "normal")

    def test_flujo_con_errores_muestra_todos_y_no_llena_salida(self):
        self.app.cargar_texto("MAL")
        self.app.solucionar()
        self.assertEqual(self._salida(), "")
        self.assertEqual(self._filas(), [])
        self.assertEqual(self.app.lbl_n.cget("text"), "—")
        self.assertTrue(self.app.marco_errores.grid_info())
        texto_errores = self.app.errores.get("1.0", "end-1c")
        for error in ERRORES:
            self.assertIn(error, texto_errores)
        self.assertIn("2 errores", self.app.lbl_errores.cget("text"))
        self.assertEqual(str(self.app.btn_copiar.cget("state")), "disabled")

    def test_errores_borran_salida_previa(self):
        self.app.solucionar()
        self.assertEqual(self._salida(), CODIGO)
        self.app.cargar_texto("MAL")
        self.app.solucionar()
        self.assertEqual(self._salida(), "")

    def test_corregir_oculta_errores(self):
        self.app.cargar_texto("MAL")
        self.app.solucionar()
        self.app.cargar_texto("12\n0\n")
        self.app.solucionar()
        self.assertFalse(self.app.marco_errores.grid_info())
        self.assertEqual(self._salida(), CODIGO)

    def test_copiar_pone_texto_en_portapapeles(self):
        self.app.solucionar()
        self.app.copiar()
        self.assertEqual(self.root.clipboard_get(), CODIGO)
        self.assertIn("Copiado", self.app.lbl_estado.cget("text"))

    def test_salida_no_editable_por_teclado(self):
        self.app.solucionar()
        # Tk solo entrega teclas sintéticas a un widget visible y con foco.
        self.root.deiconify()
        self.root.update()
        self.app.salida.focus_force()
        self.root.update()
        self.app.salida.event_generate("<Key>", keysym="a", when="now")
        self.app.salida.event_generate("<Key>", keysym="BackSpace", when="now")
        self.root.clipboard_clear()
        self.root.clipboard_append("PEGADO")
        self.app.salida.event_generate("<<Paste>>")
        self.assertEqual(self._salida(), CODIGO)
        # Control: el área de entrada sí acepta las mismas pulsaciones.
        self.app.cargar_texto("")
        self.app.entrada.focus_force()
        self.root.update()
        self.app.entrada.event_generate("<Key>", keysym="a", when="now")
        self.app.entrada.event_generate("<<Paste>>")
        self.assertEqual(self.app.texto_entrada(), "aPEGADO")

    def test_error_inesperado_del_parser_se_muestra(self):
        def explota(_texto):
            raise ValueError("boom")

        self.app._parsear = explota
        self.app.solucionar()
        self.assertIn("boom", self.app.errores.get("1.0", "end-1c"))
        self.assertEqual(self._salida(), "")


if __name__ == "__main__":
    unittest.main()
