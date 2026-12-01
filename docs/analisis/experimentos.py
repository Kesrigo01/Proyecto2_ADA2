"""Experimentos del análisis de pruebas (issue #9).

Complementa `tests/ejecutar_pruebas.py` (#8), que corre los 24 casos fijos de
`tests/casos/`. Aquí se generan familias de instancias para aislar cada factor:

- serie_n      M = 5 ciudades dispersas y N creciente (10 … 2000).
- serie_m      N = 100 y M creciente (5 … 1000); cada instancia extiende la anterior.
- naturaleza   N = 100, M = 50 con seis distribuciones distintas de las ciudades.
- exactitud    300 instancias aleatorias en tamaños donde el objetivo no cabe en
               32 bits y el modelo omite niveles (S y/o la posición): mide cuántas
               veces la ubicación difiere del criterio completo y cuánto.

Todas las instancias pasan por el mismo camino que la interfaz:
`app.parser.parsear_entrada` → `app.generador.generar_minizinc` → MiniZinc, y se
comparan con la enumeración exhaustiva de `tests/casos/esperados.py`.

Uso, desde la raíz del repositorio:

    python3 docs/analisis/experimentos.py [--minizinc RUTA] [experimento ...]

Escribe un CSV por experimento en docs/analisis/datos/. Los tiempos son la
mediana de 3 corridas (1 sola si la primera supera 10 s).
"""

from __future__ import annotations

import argparse
import csv
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from statistics import median

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from app.generador import generar_minizinc  # noqa: E402
from app.parser import parsear_entrada  # noqa: E402

DATOS = Path(__file__).resolve().parent / "datos"
SOLVERS = {"gecode": "Gecode", "chuffed": "Chuffed", "cp-sat": "CP-SAT"}
LIMITE_S = 120
REPETICIONES = 3
SEMILLA = 2025
MINIZINC_LOCAL = [
    Path.home() / ".local/opt/MiniZincIDE-2.11.0-x86_64-linux-gnu/bin/minizinc",
    Path.home() / "tools/MiniZincIDE-2.11.0-x86_64-linux-gnu/bin/minizinc",
]

_RE = re.compile(
    r"Ubicación: \((\d+), (\d+)\).*?Distancia máxima: (\d+).*?"
    r"Desbalance \(max-min\): (\d+).*?Suma de distancias: (\d+).*?"
    r"Niveles del objetivo: ([^\n]+)", re.S)


def buscar_minizinc(ruta: str | None) -> str:
    if ruta:
        return ruta
    if shutil.which("minizinc"):
        return "minizinc"
    for candidata in MINIZINC_LOCAL:
        if candidata.exists():
            return str(candidata)
    sys.exit("No se encontró minizinc. Usa --minizinc RUTA.")


# ------------------------------------------------------------------ referencia
def optimo(n: int, puntos: list[tuple[int, int]]):
    """Óptimo lexicográfico (D, Δ, S, x, y) por enumeración; None si es infactible."""
    ocupadas = set(puntos)
    mejor = None
    for x in range(n + 1):
        for y in range(n + 1):
            if (x, y) in ocupadas:
                continue
            d = [abs(x - a) + abs(y - b) for a, b in puntos]
            clave = (max(d), max(d) - min(d), sum(d), x, y)
            if mejor is None or clave < mejor:
                mejor = clave
    return mejor


# ------------------------------------------------------------------- ejecución
class Ejecutor:
    def __init__(self, minizinc: str):
        self.minizinc = minizinc
        self.tmp = tempfile.mkdtemp(prefix="concierto-")  # aquí caen core dumps, si los hay

    def una_vez(self, codigo: str, solver: str) -> dict:
        ruta = Path(self.tmp) / "modelo.mzn"
        ruta.write_text(codigo, encoding="utf-8")
        inicio = time.perf_counter()
        try:
            p = subprocess.run(
                [self.minizinc, "--solver", solver, "--statistics",
                 "--time-limit", str(LIMITE_S * 1000), str(ruta)],
                capture_output=True, text=True, cwd=self.tmp, timeout=LIMITE_S + 30)
            salida = p.stdout + p.stderr
        except subprocess.TimeoutExpired:
            salida = ""
        total = time.perf_counter() - inicio
        stat = lambda k: [float(v) for v in re.findall(rf"mzn-stat: {k}=([0-9.eE+-]+)", salida)]
        r = {"estado": "sin resultado", "x": None, "y": None, "D": None, "Delta": None,
             "S": None, "niveles": "", "t_compilacion": (stat("flatTime") or [None])[-1],
             "t_solver": (stat("solveTime") or [None])[-1], "t_total": total}
        m = _RE.search(salida)
        if "=====UNSATISFIABLE=====" in salida:
            r["estado"] = "infactible"
        elif m:
            r["estado"] = "óptimo" if "==========" in salida else "sin probar óptimo"
            x, y, d, delta, s, niveles = m.groups()
            r.update(x=int(x), y=int(y), D=int(d), Delta=int(delta), S=int(s),
                     niveles=niveles.strip())
        elif "rror" in salida:
            r["estado"] = "error"
        return r

    def medir(self, codigo: str, solver: str, repeticiones: int = REPETICIONES) -> dict:
        corridas = [self.una_vez(codigo, solver)]
        if corridas[0]["t_total"] < 10:
            corridas += [self.una_vez(codigo, solver) for _ in range(repeticiones - 1)]
        r = dict(corridas[0])
        for k in ("t_compilacion", "t_solver", "t_total"):
            v = [c[k] for c in corridas if c[k] is not None]
            r[k] = round(median(v), 4) if v else None
        return r


def texto_instancia(n: int, puntos: list[tuple[int, int]]) -> str:
    return "\n".join([str(n), str(len(puntos))]
                     + [f"C{i} {x} {y}" for i, (x, y) in enumerate(puntos, 1)]) + "\n"


def evaluar(ej: Ejecutor, nombre: str, n: int, puntos, solvers, extra=None,
            repeticiones=REPETICIONES) -> list[dict]:
    inst = parsear_entrada(texto_instancia(n, puntos))
    codigo = generar_minizinc(inst.n, [(c.nombre, c.x, c.y) for c in inst.ciudades])
    t0 = time.perf_counter()
    ref = optimo(n, puntos)
    t_enum = round(time.perf_counter() - t0, 4)
    filas = []
    for solver in solvers:
        r = ej.medir(codigo, solver, repeticiones)
        exacto = ref is None and r["estado"] == "infactible" or ref is not None and \
            (r["D"], r["Delta"], r["S"], r["x"], r["y"]) == ref
        fila = {"instancia": nombre, **(extra or {}), "N": n, "M": len(puntos),
                "solver": SOLVERS[solver], **r,
                "opt_x": ref and ref[3], "opt_y": ref and ref[4], "opt_D": ref and ref[0],
                "opt_Delta": ref and ref[1], "opt_S": ref and ref[2],
                "exacto": exacto, "t_enumeracion": t_enum}
        print(f"  {nombre:<28} {SOLVERS[solver]:<8} {r['estado']:<10} "
              f"({r['x']}, {r['y']}) D={r['D']} Δ={r['Delta']} S={r['S']} "
              f"[{r['niveles']}] {'=' if exacto else '≠'} {r['t_total']:.2f}s", flush=True)
        filas.append(fila)
    return filas


def guardar(nombre: str, filas: list[dict]) -> None:
    DATOS.mkdir(exist_ok=True)
    columnas = list(dict.fromkeys(k for f in filas for k in f))
    with (DATOS / nombre).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columnas)
        w.writeheader()
        w.writerows(filas)
    print(f"→ {DATOS / nombre}", flush=True)


# ----------------------------------------------------------- generar instancias
def dispersas(n, m, rng, base=()):
    puntos, usados = list(base), set(base)
    while len(puntos) < m:
        p = (rng.randint(0, n), rng.randint(0, n))
        if p not in usados:
            usados.add(p)
            puntos.append(p)
    return puntos


def agrupadas(n, m, rng, centros, dispersion=0.04):
    puntos, usados = [], set()
    while len(puntos) < m:
        cx, cy = centros[len(puntos) % len(centros)]
        p = (min(n, max(0, round(rng.gauss(cx * n, n * dispersion)))),
             min(n, max(0, round(rng.gauss(cy * n, n * dispersion)))))
        if p not in usados:
            usados.add(p)
            puntos.append(p)
    return puntos


def distribuciones(n: int, m: int) -> dict[str, list[tuple[int, int]]]:
    rng = random.Random(SEMILLA)
    perimetro = ([(x, 0) for x in range(n + 1)] + [(n, y) for y in range(1, n + 1)]
                 + [(x, n) for x in range(n - 1, -1, -1)] + [(0, y) for y in range(n - 1, 0, -1)])
    lado = round(m ** 0.5)
    malla = [(round(i * n / (lado - 1)), round(j * n / (lado - 1)))
             for i in range(lado) for j in range(lado)]
    return {
        "dispersas": dispersas(n, m, rng),
        "agrupadas en un rincón": agrupadas(n, m, rng, [(0.1, 0.1)]),
        "dos grupos opuestos": agrupadas(n, m, rng, [(0.1, 0.1), (0.9, 0.9)]),
        "colineales": [(round(i * n / (m - 1)), n // 2) for i in range(m)],
        "sobre el perímetro": [perimetro[i * len(perimetro) // m] for i in range(m)],
        "malla regular": dispersas(n, m, rng, base=malla[:m]),
    }


# ----------------------------------------------------------------- experimentos
def exp_serie_n(ej):
    rng = random.Random(SEMILLA)
    relativas = [(rng.random(), rng.random()) for _ in range(5)]
    filas = []
    for n in (10, 25, 50, 100, 250, 500, 1000, 2000):
        puntos = list(dict.fromkeys((round(a * n), round(b * n)) for a, b in relativas))
        filas += evaluar(ej, f"N={n}", n, puntos, SOLVERS)
    guardar("serie_n.csv", filas)


def exp_serie_m(ej):
    rng = random.Random(SEMILLA)
    puntos, filas = [], []
    for m in (5, 10, 20, 50, 100, 200, 500, 1000):
        puntos = dispersas(100, m, rng, base=puntos)
        filas += evaluar(ej, f"M={m}", 100, puntos, SOLVERS)
    guardar("serie_m.csv", filas)


def exp_naturaleza(ej):
    filas = []
    for nombre, puntos in distribuciones(100, 49).items():
        assert len(set(puntos)) == len(puntos) == 49, nombre
        filas += evaluar(ej, nombre, 100, puntos, SOLVERS, {"distribucion": nombre})
    guardar("naturaleza.csv", filas)


def exp_exactitud(ej):
    """Instancias aleatorias donde el objetivo pierde niveles por los 32 bits."""
    rng = random.Random(SEMILLA)
    filas = []
    # Los tres primeros tamaños solo pierden el nivel de posición; los tres
    # últimos pierden también la suma S (ver «Niveles del objetivo»).
    tamanos = [(40, 3), (60, 10), (100, 30), (500, 5), (300, 20), (200, 50)]
    for n, m in tamanos:
        for k in range(25):
            puntos = (dispersas(n, m, rng) if k % 3 == 0 else
                      agrupadas(n, m, rng, [(rng.random(), rng.random())
                                            for _ in range(1 + k % 3)], 0.15))
            filas += evaluar(ej, f"N={n} M={m} #{k}", n, puntos, ("gecode",),
                             {"semilla_k": k}, repeticiones=1)
    guardar("exactitud.csv", filas)


EXPERIMENTOS = {"serie_n": exp_serie_n, "serie_m": exp_serie_m,
                "naturaleza": exp_naturaleza, "exactitud": exp_exactitud}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--minizinc")
    ap.add_argument("experimentos", nargs="*", help=", ".join(EXPERIMENTOS))
    args = ap.parse_args()
    desconocidos = set(args.experimentos) - set(EXPERIMENTOS)
    if desconocidos:
        ap.error(f"experimentos desconocidos: {', '.join(sorted(desconocidos))}")
    mz = buscar_minizinc(args.minizinc)
    print(subprocess.run([mz, "--version"], capture_output=True, text=True).stdout.splitlines()[0])
    ej = Ejecutor(mz)
    for nombre in args.experimentos or EXPERIMENTOS:
        print(f"== {nombre}", flush=True)
        EXPERIMENTOS[nombre](ej)
    shutil.rmtree(ej.tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
