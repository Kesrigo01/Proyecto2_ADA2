"""Resume los CSV de docs/analisis/datos/ en las tablas de docs/analisis/tablas.md.

Uso, desde la raíz del repositorio (después de experimentos.py):

    python3 docs/analisis/resumir.py
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
DATOS = CARPETA / "datos"
SOLVERS = ("Gecode", "Chuffed", "CP-SAT")


def leer(nombre: str) -> list[dict]:
    with (DATOS / nombre).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v: str) -> float | None:
    return float(v) if v not in ("", "None") else None


def seg(v: str) -> str:
    x = num(v)
    return "—" if x is None else f"{x:.3f}".replace(".", ",")


def niveles(v: str) -> str:
    return (v.replace(", ", " · ").replace("desbalance", "Δ").replace("suma", "S")
             .replace("posición", "(x, y)"))


def tabla(encabezado: list[str], filas: list[list], alineacion: str) -> list[str]:
    return ["| " + " | ".join(encabezado) + " |",
            "| " + " | ".join("---:" if a == "r" else "---" for a in alineacion) + " |",
            *("| " + " | ".join(str(c) for c in f) + " |" for f in filas)]


def por_instancia(filas: list[dict]) -> dict[str, dict[str, dict]]:
    agrupado: dict[str, dict[str, dict]] = defaultdict(dict)
    for f in filas:
        agrupado[f["instancia"]][f["solver"]] = f
    return agrupado


def tabla_serie(nombre: str, variable: str) -> list[str]:
    filas = []
    for _, s in por_instancia(leer(nombre)).items():
        g = s["Gecode"]
        ok = "sí" if g["exacto"] == "True" else f"no (óptimo: ({g['opt_x']}, {g['opt_y']}), S={g['opt_S']})"
        filas.append([g[variable], f"({g['x']}, {g['y']})", g["D"], g["Delta"], g["S"],
                      niveles(g["niveles"]), ok,
                      *(seg(s[sv]["t_solver"]) for sv in SOLVERS),
                      seg(g["t_enumeracion"])])
    return tabla([variable, "Ubicación", "D", "Δ", "S", "Niveles del objetivo",
                  "¿Óptimo del criterio?", *(f"{sv} (s)" for sv in SOLVERS), "Enumeración (s)"],
                 filas, "rlrrrllrrrr")


def tabla_naturaleza() -> list[str]:
    filas = []
    for nombre, s in por_instancia(leer("naturaleza.csv")).items():
        g = s["Gecode"]
        filas.append([nombre, f"({g['x']}, {g['y']})", g["D"], g["Delta"], g["S"],
                      f"{int(g['Delta']) / int(g['D']):.2f}".replace(".", ","),
                      "sí" if g["exacto"] == "True" else "no",
                      *(seg(s[sv]["t_solver"]) for sv in SOLVERS)])
    return tabla(["Distribución", "Ubicación", "D", "Δ", "S", "Δ / D", "¿Óptimo?",
                  *(f"{sv} (s)" for sv in SOLVERS)], filas, "llrrrrlrrr")


def tabla_exactitud() -> list[str]:
    grupos: dict[tuple, list[dict]] = defaultdict(list)
    for f in leer("exactitud.csv"):
        grupos[(int(f["N"]), int(f["M"]))].append(f)
    filas = []
    for (n, m), fs in grupos.items():
        exactas = sum(f["exacto"] == "True" for f in fs)
        dd = sum(f["D"] == f["opt_D"] and f["Delta"] == f["opt_Delta"] for f in fs)
        exceso = [int(f["S"]) - int(f["opt_S"]) for f in fs]
        rel = [(int(f["S"]) - int(f["opt_S"])) / int(f["opt_S"]) for f in fs]
        con_exceso = [e for e in exceso if e > 0]
        filas.append([n, m, niveles(fs[0]["niveles"]), len(fs), f"{dd}/{len(fs)}",
                      f"{exactas}/{len(fs)}",
                      f"{sum(e == 0 for e in exceso)}/{len(fs)}",
                      max(exceso), f"{100 * max(rel):.1f} %".replace(".", ","),
                      f"{sum(con_exceso) / len(con_exceso):.1f}".replace(".", ",") if con_exceso else "—"])
    return tabla(["N", "M", "Niveles del objetivo", "Instancias", "D y Δ óptimos",
                  "Ubicación exacta", "S mínima", "Exceso máx. de S (km)",
                  "Exceso máx. relativo", "Exceso medio cuando hay (km)"],
                 filas, "rrlrrrrrrr")


def main() -> None:
    md = ["# Tablas del análisis (generadas)", "",
          "Generado por `docs/analisis/resumir.py` a partir de `docs/analisis/datos/`. "
          "No editar a mano. Tiempos: `solveTime` de MiniZinc (mediana de 3 corridas), "
          "sin la compilación a FlatZinc (≈ 0,1–0,2 s por corrida). La ubicación y las "
          "métricas son las de Gecode; Chuffed y CP-SAT se comparan en el texto.", "",
          "## Tabla A. Serie en N (M = 5, mismas posiciones relativas)", "",
          *tabla_serie("serie_n.csv", "N"), "",
          "## Tabla B. Serie en M (N = 100, cada instancia extiende la anterior)", "",
          *tabla_serie("serie_m.csv", "M"), "",
          "## Tabla C. Naturaleza de la entrada (N = 100, M = 49)", "",
          *tabla_naturaleza(), "",
          "## Tabla D. Exactitud del objetivo truncado a 32 bits (Gecode)", "",
          *tabla_exactitud(), ""]
    (CARPETA / "tablas.md").write_text("\n".join(md), encoding="utf-8")
    print(f"→ {CARPETA / 'tablas.md'}")


if __name__ == "__main__":
    main()
