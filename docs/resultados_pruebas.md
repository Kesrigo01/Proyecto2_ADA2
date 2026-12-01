# Resultados de las pruebas (issue #8)

Se ejecutó el código MiniZinc que genera la app (`app/parser.py` → `app/generador.py`) para los 24 casos de `tests/casos/`. Cada resultado se comparó con la enumeración de `tests/casos/esperados.py`, que no usa MiniZinc.

| Solver | Casos que coinciden | Tabla completa |
| --- | ---: | --- |
| OR Tools CP-SAT 9.15 | 24 de 24 | [resultados_pruebas_cp-sat.md](resultados_pruebas_cp-sat.md) |
| Gecode 6.6.0 | 19 de 24 | [resultados_pruebas_gecode.md](resultados_pruebas_gecode.md) |

Cada tabla registra posición elegida, D, Δ, S, estado (óptimo o infactible), tiempo de solve y tiempo total, y las distancias a cada ciudad en los casos con M ≤ 6.

## Reproducir

Desde la raíz del repositorio, con MiniZinc 2.11 y Python 3:

```sh
python3 tests/ejecutar_pruebas.py --solver cp-sat
python3 tests/ejecutar_pruebas.py --solver gecode
```

El script busca `minizinc` en el `PATH` o en `~/tools/MiniZincIDE-2.11.0-x86_64-linux-gnu/bin/`. Con `--minizinc RUTA` se indica otra ubicación. Los tiempos son la mediana de 3 ejecuciones.

## Hallazgo: Gecode falla en los casos 21 a 25

Con Gecode, los casos 21 a 25 terminan en error de compilación, por ejemplo `The literal '412539967129' of the type int is out of range (-2147483646..2147483646)`. Gecode usa enteros de 32 bits. El objetivo lexicográfico de `minizinc/concierto.mzn` combina D, Δ, S y la posición en una sola suma con pesos, y esa suma supera 2³¹ cuando N ≥ 100 con M ≥ 5. Los casos 01 a 20 sí caben.

CP-SAT usa 64 bits y resuelve los 24 casos. El resultado es el mismo en los 19 casos donde ambos solvers terminan.

Consecuencia para la issue #5: el código generado sirve sin edición con CP-SAT. En el IDE de MiniZinc, el solver por defecto es Gecode, así que hay que elegir CP-SAT para N ≥ 100. Una alternativa es cambiar el modelo para que no necesite pesos tan grandes. Está pendiente de decidir.

## Verificación manual de casos pequeños

- **09 (cruz, N=4).** Las ciudades están en (0,2), (4,2), (2,0) y (2,4). En (2,2) las cuatro distancias son 2, así que D=2, Δ=0 y S=8. Ningún punto tiene D<2, porque una ciudad queda a 2 km del centro y otra del lado opuesto. Coincide con la salida.
- **12 (adyacentes, N=4).** Las ciudades (1,1) y (1,2) son vecinas. Un punto a distancia ≤1 de ambas solo puede ser una de ellas, que está excluida, así que D≥2. Sus distancias tienen siempre distinta paridad, así que Δ≥1. (0,1) da distancias 1 y 2 (D=2, Δ=1, S=3) y es el de menor x entre los óptimos. Coincide.
- **06, 11 y 19.** Verificados a mano en `tests/casos/README.md`, sección «Comprobaciones a mano». Coinciden con la salida.
- **18.** Las cuatro ciudades ocupan las cuatro casillas de N=1, así que MiniZinc responde `UNSATISFIABLE`.

## Tiempos con CP-SAT

Los casos 01 a 21 se resuelven en menos de 0,1 s en total.

| Serie | Caso | N | M | Solve (s) |
| --- | --- | ---: | ---: | ---: |
| N variable (M=5) | 20 | 10 | 5 | 0,01 |
| | 21 | 100 | 5 | 0,02 |
| | 22 | 1000 | 5 | 0,47 |
| M variable (N=100) | 21 | 100 | 5 | 0,02 |
| | 23 | 100 | 20 | 0,18 |
| | 24 | 100 | 100 | 1,21 |
| | 25 | 100 | 500 | 15,28 |

El tiempo crece más con M que con N. Pasar de M=100 a M=500 multiplica el tiempo por 13. Pasar de N=100 a N=1000 lo multiplica por 24, pero con M=5 el valor absoluto sigue por debajo de 0,5 s. Los tiempos de un solo equipo varían entre ejecuciones; la tabla guarda la mediana de 3.
