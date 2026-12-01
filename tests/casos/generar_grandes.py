"""Regenera las dos series de escala con semilla fija."""

from pathlib import Path
from random import Random

CARPETA = Path(__file__).resolve().parent
SEMILLA = 7
SERIES = (
    (20, 10, 5),
    (21, 100, 5),
    (22, 1000, 5),
    (23, 100, 20),
    (24, 100, 100),
    (25, 100, 500),
)


def main():
    # El mismo flujo de pares normalizados conserva la distribución al variar N
    # y hace que cada conjunto de M menor sea prefijo del siguiente con N fijo.
    for numero, n, m in SERIES:
        azar = Random(SEMILLA)
        ocupadas = set()
        filas = [str(n), str(m)]
        while len(ocupadas) < m:
            punto = (int(azar.random() * (n + 1)), int(azar.random() * (n + 1)))
            if punto in ocupadas:
                continue
            ocupadas.add(punto)
            x, y = punto
            filas.append(f"C{len(ocupadas):03d} {x} {y}")
        archivo = CARPETA / f"{numero:02d}-escala-n{n}-m{m}-dispersas.txt"
        archivo.write_text("\n".join(filas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
