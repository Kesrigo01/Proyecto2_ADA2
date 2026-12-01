"""Generador de código MiniZinc (issue #5).

Recibe la entrada ya parseada y validada (issue #4) y devuelve el texto de un
programa MiniZinc completo: datos embebidos + modelo de minizinc/concierto.mzn.
No resuelve el problema; solo produce el código para copiar y ejecutar.
"""

from pathlib import Path

RUTA_MODELO = Path(__file__).resolve().parent.parent / "minizinc" / "concierto.mzn"


def _cadena_minizinc(texto):
    """Literal de cadena MiniZinc con escapes."""
    escapado = (
        texto.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", " ")
        .replace("\r", " ")
    )
    return f'"{escapado}"'


def generar_minizinc(n, ciudades):
    """Devuelve el programa MiniZinc para la instancia.

    n: lado del Valle (int >= 0).
    ciudades: lista de tuplas (nombre, x, y), con al menos una ciudad.
    """
    if n < 0:
        raise ValueError("N debe ser >= 0.")
    if not ciudades:
        raise ValueError("Se requiere al menos una ciudad.")

    nombres = ", ".join(_cadena_minizinc(c[0]) for c in ciudades)
    xs = ", ".join(str(int(c[1])) for c in ciudades)
    ys = ", ".join(str(int(c[2])) for c in ciudades)

    datos = (
        "% ---- Datos de la instancia ----\n"
        f"N = {int(n)};\n"
        f"M = {len(ciudades)};\n"
        f"nombre = [{nombres}];\n"
        f"cx = [{xs}];\n"
        f"cy = [{ys}];\n"
    )
    modelo = RUTA_MODELO.read_text(encoding="utf-8")
    return f"{datos}\n% ---- Modelo ----\n{modelo}"
