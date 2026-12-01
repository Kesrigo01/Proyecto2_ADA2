"""Ejecuta en MiniZinc el código generado por la app para cada caso de tests/casos.

Para cada archivo: parsea la entrada, genera el código con la app, lo ejecuta
con MiniZinc, compara con el resultado esperado (enumeración, esperados.py) y
escribe docs/resultados_pruebas.md.

Uso (desde la raíz del repositorio):
    python3 tests/ejecutar_pruebas.py [--minizinc RUTA] [--solver cp-sat]
                                      [--repeticiones 3] [--timeout 300]
"""

import argparse
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from time import monotonic

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent / "casos"))

from app.generador import generar_minizinc  # noqa: E402
from app.parser import parsear_entrada  # noqa: E402
import esperados  # noqa: E402

CASOS = RAIZ / "tests" / "casos"
MINIZINC_LOCAL = Path.home() / "tools/MiniZincIDE-2.11.0-x86_64-linux-gnu/bin/minizinc"


def buscar_minizinc(ruta):
    if ruta:
        return ruta
    if shutil.which("minizinc"):
        return "minizinc"
    if MINIZINC_LOCAL.exists():
        return str(MINIZINC_LOCAL)
    sys.exit("No se encontró minizinc. Usa --minizinc RUTA.")


def ejecutar(minizinc, solver, codigo, timeout):
    """Devuelve (estado, texto de salida, segundos de pared, segundos de solve)."""
    with tempfile.NamedTemporaryFile("w", suffix=".mzn", delete=False, encoding="utf-8") as f:
        f.write(codigo)
        ruta = f.name
    inicio = monotonic()
    try:
        r = subprocess.run(
            [minizinc, "--solver", solver, "--statistics", ruta],
            capture_output=True, text=True, timeout=timeout, encoding="utf-8",
        )
    except subprocess.TimeoutExpired:
        return "timeout", "", monotonic() - inicio, None
    finally:
        Path(ruta).unlink(missing_ok=True)
    pared = monotonic() - inicio
    salida = r.stdout
    m = re.search(r"%%%mzn-stat: solveTime=([\d.eE+-]+)", salida)
    solve = float(m.group(1)) if m else None
    if "=====UNSATISFIABLE=====" in salida:
        return "infactible", salida, pared, solve
    if "==========" in salida:
        return "óptimo", salida, pared, solve
    return "error", salida + r.stderr, pared, solve


def leer_salida(salida):
    """Extrae posición, métricas y distancias de la salida del modelo."""
    pos = re.search(r"Ubicación: \((\d+), (\d+)\)", salida)
    d = re.search(r"Distancia máxima: (\d+)", salida)
    b = re.search(r"Desbalance \(max-min\): (\d+)", salida)
    s = re.search(r"Suma de distancias: (\d+)", salida)
    niveles = re.search(r"Niveles del objetivo: (.+)", salida)
    dist = re.findall(r"^  (.+): (\d+)$", salida, flags=re.M)
    return {
        "pos": (int(pos[1]), int(pos[2])),
        "D": int(d[1]), "B": int(b[1]), "S": int(s[1]),
        "dist": [(n, int(v)) for n, v in dist],
        "niveles": niveles[1].split(", ") if niveles else [],
    }


def texto_obtenido(r):
    x, y = r["pos"]
    return f"({x}, {y}), D={r['D']}, Δ={r['B']}, S={r['S']}"


def comprobar_parcial(inst, ciudades, r, esperado):
    """Casos donde el objetivo omite niveles por el límite de 32 bits.

    Se acepta si la posición está libre, sus métricas recalculadas coinciden
    con las reportadas y los niveles que sí entraron (D, Δ y a veces S)
    igualan a los esperados.
    """
    x, y = r["pos"]
    if (x, y) in {(a, b) for _, a, b in ciudades}:
        return False, ""
    d = [abs(x - a) + abs(y - b) for _, a, b in ciudades]
    if (max(d), max(d) - min(d), sum(d)) != (r["D"], r["B"], r["S"]):
        return False, ""
    m = re.match(r"\(\d+, \d+\), D=(\d+), Δ=(\d+), S=(\d+)", esperado)
    ed, eb, es = map(int, m.groups())
    if (r["D"], r["B"]) != (ed, eb):
        return False, ""
    if "suma" in r["niveles"] and r["S"] != es:
        return False, ""
    return True, " (niveles: " + ", ".join(r["niveles"]) + ")"


def fmt(seg):
    return "n/d" if seg is None else f"{seg:.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minizinc")
    ap.add_argument("--solver", default="cp-sat")
    ap.add_argument("--repeticiones", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()
    salida_md = RAIZ / "docs" / f"resultados_pruebas_{args.solver}.md"
    mz = buscar_minizinc(args.minizinc)
    version = subprocess.run([mz, "--version"], capture_output=True, text=True).stdout.splitlines()[0]

    filas, detalle, fallos = [], [], 0
    for archivo in sorted(CASOS.glob("*.txt")):
        inst = parsear_entrada(archivo.read_text(encoding="utf-8"))
        ciudades = [(c.nombre, c.x, c.y) for c in inst.ciudades]
        codigo = generar_minizinc(inst.n, ciudades)
        esperado = esperados.resultado(inst.n, ciudades)

        paredes, solves = [], []
        for _ in range(args.repeticiones):
            estado, salida, pared, solve = ejecutar(mz, args.solver, codigo, args.timeout)
            paredes.append(pared)
            if solve is not None:
                solves.append(solve)
            if estado in ("timeout", "error"):
                break
        nota = ""
        pared = statistics.median(paredes)
        solve = statistics.median(solves) if solves else None

        if estado == "infactible":
            obtenido, ok = "infactible", esperado == "infactible"
        elif estado == "óptimo":
            r = leer_salida(salida)
            obtenido = texto_obtenido(r)
            ok = obtenido == esperado
            nota = ""
            if not ok and "posición" not in r["niveles"]:
                ok, nota = comprobar_parcial(inst, ciudades, r, esperado)
            if inst.m <= 6:
                detalle.append((archivo.name, r))
        else:
            obtenido, ok = estado, False
        fallos += not ok
        if estado == "óptimo" and ok and nota:
            obtenido += nota
        filas.append(
            f"| [{archivo.name}](../tests/casos/{archivo.name}) | {inst.n} | {inst.m} | {estado} "
            f"| {obtenido} | {fmt(solve)} | {fmt(pared)} | {'✓' if ok else '✗ (esperado: ' + esperado + ')'} |"
        )
        print(f"{archivo.name}: {estado} {obtenido} {fmt(pared)} s {'OK' if ok else 'FALLO'}", flush=True)

    md = [
        "# Resultados de las pruebas en MiniZinc",
        "",
        f"- Solver: `{args.solver}`, {version}.",
        f"- Repeticiones por caso: {args.repeticiones}. Los tiempos son la mediana.",
        "- Entrada: el código se genera con `app/generador.py` a partir de `app/parser.py`, sobre los archivos de `tests/casos/`.",
        "- Criterio: minimizar `(D, Δ, S, x, y)`. D es la distancia máxima, Δ la diferencia entre máxima y mínima, S la suma. Distancias Manhattan.",
        "- «Esperado» sale de la enumeración de `tests/casos/esperados.py`, independiente del modelo.",
        "- «Solve (s)» es `solveTime` de MiniZinc. «Total (s)» es el tiempo de pared del proceso, que incluye la compilación a FlatZinc.",
        "",
        "Reproducir, desde la raíz del repositorio:",
        "",
        "```sh",
        f"python3 tests/ejecutar_pruebas.py --solver {args.solver}",
        "```",
        "",
        f"Resultado: {len(filas) - fallos} de {len(filas)} casos coinciden con lo esperado.",
        "",
        "| Archivo | N | M | Estado | Posición y métricas | Solve (s) | Total (s) | Coincide |",
        "| --- | ---: | ---: | --- | --- | ---: | ---: | :---: |",
        *filas,
        "",
        "## Distancias a cada ciudad (casos con M ≤ 6)",
        "",
    ]
    for nombre, r in detalle:
        d = ", ".join(f"{n}: {v}" for n, v in r["dist"])
        md.append(f"- **{nombre}**: {d}")
    salida_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\n{len(filas) - fallos}/{len(filas)} coinciden. Escrito {salida_md}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
