# Resultados de las pruebas (issue #8)

Se ejecutó el código MiniZinc que genera la app (`app/parser.py` → `app/generador.py`) para los 24 casos de `tests/casos/`. Cada resultado se comparó con la enumeración de `tests/casos/esperados.py`, que no usa MiniZinc.

| Solver | Casos que coinciden | Tabla completa |
| --- | ---: | --- |
| Gecode 6.6.0 (por defecto en el IDE) | 24 de 24 | [resultados_pruebas_gecode.md](resultados_pruebas_gecode.md) |
| OR Tools CP-SAT 9.15 | 24 de 24 | [resultados_pruebas_cp-sat.md](resultados_pruebas_cp-sat.md) |
| Chuffed 0.14.0 | 24 de 24 | [resultados_pruebas_chuffed.md](resultados_pruebas_chuffed.md) |

Cada tabla registra posición elegida, D, Δ, S, estado (óptimo o infactible), tiempo de solve y tiempo total, y las distancias a cada ciudad en los casos con M ≤ 6.

## Reproducir

Desde la raíz del repositorio, con MiniZinc 2.11 y Python 3:

```sh
python3 tests/ejecutar_pruebas.py --solver gecode
python3 tests/ejecutar_pruebas.py --solver cp-sat
python3 tests/ejecutar_pruebas.py --solver chuffed
```

El script busca `minizinc` en el `PATH` o en `~/tools/MiniZincIDE-2.11.0-x86_64-linux-gnu/bin/`. Con `--minizinc RUTA` se indica otra ubicación. Los tiempos son la mediana de 3 ejecuciones.

## Límite de 32 bits en Gecode y Chuffed

La primera versión del objetivo combinaba D, Δ, S y la posición en una sola suma con pesos. Con N ≥ 100, Gecode fallaba al compilar (`The literal '412539967129' of the type int is out of range`), porque Gecode y Chuffed usan enteros de 32 bits. Fallaban los casos 21 a 25.

El modelo ahora incluye los niveles por prioridad mientras la combinación quepa en 32 bits, y la salida indica cuáles entraron en la línea «Niveles del objetivo»:

| Niveles incluidos | Casos de prueba |
| --- | --- |
| D, Δ, S y posición (criterio completo) | 01 a 20 |
| D, Δ y S | 21, 23 y 24 |
| D y Δ | 22 y 25 |

Lo que no entra se resuelve con una búsqueda que prefiere menor x y luego menor y. Es una heurística: en los niveles omitidos no se garantiza el mínimo de S ni el desempate por posición. Por eso, para los casos 21 a 25 el script no exige la misma posición. Acepta el resultado si la posición está libre, sus métricas recalculadas coinciden con las reportadas y los niveles que sí entraron igualan a los esperados. En estas ejecuciones, los tres solvers devolvieron la misma posición que la enumeración en los 24 casos.

Además, el modelo se comparó contra fuerza bruta en 120 instancias aleatorias pequeñas con Gecode y con CP-SAT, y no hubo diferencias.

## Verificación manual de casos pequeños

- **09 (cruz, N=4).** Las ciudades están en (0,2), (4,2), (2,0) y (2,4). En (2,2) las cuatro distancias son 2, así que D=2, Δ=0 y S=8. Ningún punto tiene D<2, porque una ciudad queda a 2 km del centro y otra del lado opuesto. Coincide con la salida.
- **12 (adyacentes, N=4).** Las ciudades (1,1) y (1,2) son vecinas. Un punto a distancia ≤1 de ambas solo puede ser una de ellas, que está excluida, así que D≥2. Sus distancias tienen siempre distinta paridad, así que Δ≥1. (0,1) da distancias 1 y 2 (D=2, Δ=1, S=3) y es el de menor x entre los óptimos. Coincide.
- **06, 11 y 19.** Verificados a mano en `tests/casos/README.md`, sección «Comprobaciones a mano». Coinciden con la salida.
- **18.** Las cuatro ciudades ocupan las cuatro casillas de N=1, así que MiniZinc responde `UNSATISFIABLE`.

## Tiempos (solve, en segundos)

Los casos 01 a 20 se resuelven en menos de 0,1 s con los tres solvers.

| Serie | Caso | N | M | Gecode | CP-SAT | Chuffed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| N variable (M=5) | 20 | 10 | 5 | 0,00 | 0,01 | 0,00 |
| | 21 | 100 | 5 | 0,00 | 0,02 | 0,01 |
| | 22 | 1000 | 5 | 0,00 | 0,16 | 0,29 |
| M variable (N=100) | 23 | 100 | 20 | 0,00 | 0,15 | 0,06 |
| | 24 | 100 | 100 | 0,01 | 1,07 | 1,09 |
| | 25 | 100 | 500 | 0,03 | 4,04 | 0,84 |

Los tiempos de Gecode son menores en parte porque omite niveles del objetivo en los casos grandes y la búsqueda prefiere menor x y y. Los tiempos son la mediana de 3 ejecuciones en un solo equipo y varían entre ejecuciones. No son comparables entre solvers sin esa reserva.
