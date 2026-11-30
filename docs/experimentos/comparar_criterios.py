"""Compara criterios de ubicación mediante enumeración de la cuadrícula."""

import argparse
from contextlib import nullcontext
from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class Punto:
    x: int
    y: int
    distancias: tuple
    maxima: int
    minima: int
    desbalance: int
    suma: int


def leer_instancia(entrada):
    n = int(entrada.readline())
    m = int(entrada.readline())
    if n < 0 or m < 1:
        raise ValueError("Se requiere N >= 0 y M >= 1.")

    ciudades = []
    for i in range(1, m + 1):
        try:
            nombre, texto_x, texto_y = entrada.readline().rsplit(maxsplit=2)
            x, y = int(texto_x), int(texto_y)
        except ValueError as error:
            raise ValueError(f"Ciudad {i}: se esperaba nombre x y.") from error
        if not (0 <= x <= n and 0 <= y <= n):
            raise ValueError(f"Ciudad {i}: coordenadas fuera de [0, {n}].")
        ciudades.append((nombre, x, y))

    if entrada.read().strip():
        raise ValueError("Hay datos después de las M ciudades.")
    return n, ciudades


def evaluar(n, ciudades, cota):
    ocupadas = {(x, y) for _, x, y in ciudades}
    criterios = {
        "Minimax": (lambda p: (p.maxima,), lambda p: (p.desbalance, p.suma)),
        "Max−min": (lambda p: (p.desbalance,), lambda p: (p.maxima, p.suma)),
        f"Suma con desbalance <= {cota}": (
            lambda p: (p.suma,) if p.desbalance <= cota else None,
            lambda p: (p.maxima, p.desbalance),
        ),
        "Lexicográfico minimax → suma": (
            lambda p: (p.maxima, p.suma),
            lambda p: (p.desbalance,),
        ),
    }
    optimos = {nombre: [] for nombre in criterios}
    mejores = {}

    for x in range(n + 1):
        for y in range(n + 1):
            if (x, y) in ocupadas:
                continue
            distancias = tuple(abs(x - a) + abs(y - b) for _, a, b in ciudades)
            maxima, minima = max(distancias), min(distancias)
            punto = Punto(x, y, distancias, maxima, minima, maxima - minima, sum(distancias))
            for nombre, (objetivo, _) in criterios.items():
                valor = objetivo(punto)
                if valor is None:
                    continue
                if nombre not in mejores or valor < mejores[nombre]:
                    mejores[nombre] = valor
                    optimos[nombre] = [punto]
                elif valor == mejores[nombre]:
                    optimos[nombre].append(punto)

    print("Orden de las distancias:", ", ".join(nombre for nombre, _, _ in ciudades))
    for nombre, (_, desempate) in criterios.items():
        print(f"\n{nombre}")
        puntos = optimos[nombre]
        if not puntos:
            print("  Infactible.")
            continue
        for p in puntos:
            print(
                f"  ({p.x}, {p.y})  d={p.distancias}  "
                f"max={p.maxima}  min={p.minima}  max−min={p.desbalance}  suma={p.suma}"
            )
        elegido = min(puntos, key=lambda p: (desempate(p), p.x, p.y))
        print(f"  Tras desempatar: ({elegido.x}, {elegido.y})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", nargs="?", default="-", help="Ruta de entrada o - para stdin.")
    parser.add_argument("--cota", type=int, default=2, help="Desbalance máximo en km (por defecto, 2).")
    args = parser.parse_args()
    if args.cota < 0:
        parser.error("La cota debe ser no negativa.")

    try:
        origen = (
            nullcontext(sys.stdin)
            if args.archivo == "-"
            else open(args.archivo, encoding="utf-8")
        )
        with origen as entrada:
            n, ciudades = leer_instancia(entrada)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    evaluar(n, ciudades, args.cota)


if __name__ == "__main__":
    main()
