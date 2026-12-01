"""Calcula los resultados lexicográficos de los casos de prueba."""

from pathlib import Path
from runpy import run_path
from time import monotonic

CARPETA = Path(__file__).resolve().parent
COMPARADOR = CARPETA.parents[1] / "docs/experimentos/comparar_criterios.py"

LIMITE_SEGUNDOS = 30


def resultado(n, ciudades):
    # Como en comparar_criterios, se enumeran las casillas libres y se
    # calculan sus distancias Manhattan. Solo se conserva la mejor tupla.
    ocupadas = {(x, y) for _, x, y in ciudades}
    if len(ocupadas) == (n + 1) ** 2:
        return "infactible"

    limite = monotonic() + LIMITE_SEGUNDOS
    mejor = None
    for x in range(n + 1):
        for y in range(n + 1):
            if monotonic() >= limite:
                return "se obtiene en MiniZinc (#8)"
            if (x, y) in ocupadas:
                continue
            distancias = tuple(abs(x - a) + abs(y - b) for _, a, b in ciudades)
            maxima = max(distancias)
            clave = (maxima, maxima - min(distancias), sum(distancias), x, y)
            if mejor is None or clave < mejor:
                mejor = clave

    maxima, desbalance, suma, x, y = mejor
    return f"({x}, {y}), D={maxima}, Δ={desbalance}, S={suma}"


def main():
    leer_instancia = run_path(str(COMPARADOR))["leer_instancia"]
    filas = [
        "# Resultados esperados",
        "",
        "Criterio lexicográfico `(D, Δ, S, x, y)`. Distancias en km.",
        "",
        "| Archivo | N | M | Resultado esperado |",
        "| --- | ---: | ---: | --- |",
    ]
    for archivo in sorted(CARPETA.glob("*.txt")):
        with archivo.open(encoding="utf-8") as entrada:
            n, ciudades = leer_instancia(entrada)
        esperado = resultado(n, ciudades)
        filas.append(f"| [{archivo.name}]({archivo.name}) | {n} | {len(ciudades)} | {esperado} |")

    (CARPETA / "esperados.md").write_text("\n".join(filas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
