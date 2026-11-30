# STUB — será reemplazado por el issue #5 de Kevin
#
# Este archivo existe solo para que la interfaz (#6) pueda probarse de punta a
# punta mientras se escribe el generador real. NO contiene el modelo: solo
# vuelca los datos de la instancia en sintaxis MiniZinc.
"""Generador de código MiniZinc (marcador provisional)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # solo para anotaciones; no exige que parser.py exista
    from app.parser import Instancia


def _cadena_minizinc(texto: str) -> str:
    """Devuelve `texto` como literal de cadena MiniZinc, escapando lo necesario."""
    return '"' + texto.replace("\\", "\\\\").replace('"', '\\"') + '"'


def generar_minizinc(instancia: "Instancia") -> str:
    """Devuelve un .mzn de marcador con los datos de la instancia."""
    nombres = ", ".join(_cadena_minizinc(c.nombre) for c in instancia.ciudades)
    xs = ", ".join(str(c.x) for c in instancia.ciudades)
    ys = ", ".join(str(c.y) for c in instancia.ciudades)
    return (
        "% STUB — será reemplazado por el generador del issue #5.\n"
        "% Solo contiene los datos de la entrada; todavía no modela el problema.\n"
        "\n"
        f"int: n = {instancia.n};\n"
        f"int: m = {instancia.m};\n"
        f"array[1..m] of string: nombres = [{nombres}];\n"
        f"array[1..m] of int: cx = [{xs}];\n"
        f"array[1..m] of int: cy = [{ys}];\n"
        "\n"
        "solve satisfy;\n"
    )
