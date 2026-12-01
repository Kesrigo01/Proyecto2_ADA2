# Resultados de las pruebas en MiniZinc

- Solver: `cp-sat`, MiniZinc to FlatZinc converter, version 2.11.0, build 44217507450.
- Repeticiones por caso: 3. Los tiempos son la mediana.
- Entrada: el código se genera con `app/generador.py` a partir de `app/parser.py`, sobre los archivos de `tests/casos/`.
- Criterio: minimizar `(D, Δ, S, x, y)`. D es la distancia máxima, Δ la diferencia entre máxima y mínima, S la suma. Distancias Manhattan.
- «Esperado» sale de la enumeración de `tests/casos/esperados.py`, independiente del modelo.
- «Solve (s)» es `solveTime` de MiniZinc. «Total (s)» es el tiempo de pared del proceso, que incluye la compilación a FlatZinc.

Reproducir, desde la raíz del repositorio:

```sh
python3 tests/ejecutar_pruebas.py --solver cp-sat
```

Resultado: 24 de 24 casos coinciden con lo esperado.

| Archivo | N | M | Estado | Posición y métricas | Solve (s) | Total (s) | Coincide |
| --- | ---: | ---: | --- | --- | ---: | ---: | :---: |
| [01-enunciado-n12.txt](../tests/casos/01-enunciado-n12.txt) | 12 | 5 | óptimo | (5, 1), D=7, Δ=2, S=30 | 0.01 | 0.08 | ✓ |
| [02-enunciado-n10.txt](../tests/casos/02-enunciado-n10.txt) | 10 | 4 | óptimo | (1, 7), D=4, Δ=3, S=10 | 0.00 | 0.08 | ✓ |
| [03-dispersas.txt](../tests/casos/03-dispersas.txt) | 15 | 6 | óptimo | (7, 9), D=12, Δ=9, S=56 | 0.01 | 0.09 | ✓ |
| [04-agrupadas-en-rincon.txt](../tests/casos/04-agrupadas-en-rincon.txt) | 6 | 3 | óptimo | (1, 1), D=2, Δ=1, S=4 | 0.00 | 0.08 | ✓ |
| [05-dos-grupos-lejanos.txt](../tests/casos/05-dos-grupos-lejanos.txt) | 20 | 6 | óptimo | (2, 17), D=18, Δ=2, S=102 | 0.01 | 0.09 | ✓ |
| [06-colineales-horizontal-mediana-ocupada.txt](../tests/casos/06-colineales-horizontal-mediana-ocupada.txt) | 6 | 3 | óptimo | (2, 3), D=3, Δ=2, S=5 | 0.00 | 0.08 | ✓ |
| [07-colineales-vertical-en-borde.txt](../tests/casos/07-colineales-vertical-en-borde.txt) | 6 | 3 | óptimo | (1, 3), D=2, Δ=1, S=5 | 0.00 | 0.08 | ✓ |
| [08-colineales-diagonal.txt](../tests/casos/08-colineales-diagonal.txt) | 6 | 3 | óptimo | (1, 5), D=4, Δ=0, S=12 | 0.00 | 0.08 | ✓ |
| [09-simetricas-en-cruz.txt](../tests/casos/09-simetricas-en-cruz.txt) | 4 | 4 | óptimo | (2, 2), D=2, Δ=0, S=8 | 0.00 | 0.08 | ✓ |
| [10-cuatro-esquinas.txt](../tests/casos/10-cuatro-esquinas.txt) | 5 | 4 | óptimo | (2, 2), D=6, Δ=2, S=20 | 0.00 | 0.08 | ✓ |
| [11-esquinas-opuestas-muchos-empates.txt](../tests/casos/11-esquinas-opuestas-muchos-empates.txt) | 4 | 2 | óptimo | (0, 4), D=4, Δ=0, S=8 | 0.00 | 0.08 | ✓ |
| [12-dos-ciudades-adyacentes.txt](../tests/casos/12-dos-ciudades-adyacentes.txt) | 4 | 2 | óptimo | (0, 1), D=2, Δ=1, S=3 | 0.00 | 0.08 | ✓ |
| [13-colineales-horizontal-mediana-libre.txt](../tests/casos/13-colineales-horizontal-mediana-libre.txt) | 6 | 2 | óptimo | (3, 3), D=2, Δ=0, S=4 | 0.00 | 0.08 | ✓ |
| [14-una-ciudad-interior.txt](../tests/casos/14-una-ciudad-interior.txt) | 4 | 1 | óptimo | (1, 2), D=1, Δ=0, S=1 | 0.00 | 0.08 | ✓ |
| [15-una-ciudad-en-esquina.txt](../tests/casos/15-una-ciudad-en-esquina.txt) | 4 | 1 | óptimo | (0, 1), D=1, Δ=0, S=1 | 0.00 | 0.08 | ✓ |
| [16-una-ciudad-n1.txt](../tests/casos/16-una-ciudad-n1.txt) | 1 | 1 | óptimo | (0, 1), D=1, Δ=0, S=1 | 0.00 | 0.08 | ✓ |
| [18-cuadricula-llena-n1.txt](../tests/casos/18-cuadricula-llena-n1.txt) | 1 | 4 | infactible | infactible | 0.00 | 0.08 | ✓ |
| [19-cuadricula-casi-llena-n1.txt](../tests/casos/19-cuadricula-casi-llena-n1.txt) | 1 | 3 | óptimo | (1, 1), D=2, Δ=1, S=4 | 0.00 | 0.08 | ✓ |
| [20-escala-n10-m5-dispersas.txt](../tests/casos/20-escala-n10-m5-dispersas.txt) | 10 | 5 | óptimo | (4, 3), D=6, Δ=4, S=22 | 0.01 | 0.08 | ✓ |
| [21-escala-n100-m5-dispersas.txt](../tests/casos/21-escala-n100-m5-dispersas.txt) | 100 | 5 | óptimo | (37, 31), D=52, Δ=31, S=193 | 0.02 | 0.09 | ✓ |
| [22-escala-n1000-m5-dispersas.txt](../tests/casos/22-escala-n1000-m5-dispersas.txt) | 1000 | 5 | óptimo | (377, 312), D=514, Δ=301, S=1917 | 0.47 | 0.55 | ✓ |
| [23-escala-n100-m20-dispersas.txt](../tests/casos/23-escala-n100-m20-dispersas.txt) | 100 | 20 | óptimo | (53, 32), D=73, Δ=68, S=956 | 0.18 | 0.26 | ✓ |
| [24-escala-n100-m100-dispersas.txt](../tests/casos/24-escala-n100-m100-dispersas.txt) | 100 | 100 | óptimo | (53, 53), D=94, Δ=84, S=5316 | 1.21 | 1.29 | ✓ |
| [25-escala-n100-m500-dispersas.txt](../tests/casos/25-escala-n100-m500-dispersas.txt) | 100 | 500 | óptimo | (50, 50), D=94, Δ=91, S=25993 | 15.28 | 15.39 | ✓ |

## Distancias a cada ciudad (casos con M ≤ 6)

- **01-enunciado-n12.txt**: Palmira: 5, Cali: 6, Buga: 7, Tulua: 7, RioFrio: 5
- **02-enunciado-n10.txt**: La Unión: 2, Cali: 4, Tuluá: 1, San Pedro: 3
- **03-dispersas.txt**: Cali: 12, Palmira: 8, Buga: 10, Tuluá: 3, La Unión: 11, San Pedro: 12
- **04-agrupadas-en-rincon.txt**: Cali: 2, Palmira: 1, Buga: 1
- **05-dos-grupos-lejanos.txt**: Cali: 17, Palmira: 16, Buga: 16, Tuluá: 17, La Unión: 18, San Pedro: 18
- **06-colineales-horizontal-mediana-ocupada.txt**: Cali: 1, Palmira: 1, Buga: 3
- **07-colineales-vertical-en-borde.txt**: Cali: 2, Palmira: 1, Buga: 2
- **08-colineales-diagonal.txt**: Cali: 4, Palmira: 4, Buga: 4
- **09-simetricas-en-cruz.txt**: Cali: 2, Palmira: 2, Buga: 2, Tuluá: 2
- **10-cuatro-esquinas.txt**: Cali: 4, Palmira: 5, Buga: 5, Tuluá: 6
- **11-esquinas-opuestas-muchos-empates.txt**: Cali: 4, Palmira: 4
- **12-dos-ciudades-adyacentes.txt**: Cali: 1, Palmira: 2
- **13-colineales-horizontal-mediana-libre.txt**: Cali: 2, Palmira: 2
- **14-una-ciudad-interior.txt**: Cali: 1
- **15-una-ciudad-en-esquina.txt**: Cali: 1
- **16-una-ciudad-n1.txt**: Cali: 1
- **19-cuadricula-casi-llena-n1.txt**: Cali: 2, Palmira: 1, Buga: 1
- **20-escala-n10-m5-dispersas.txt**: C001: 3, C002: 6, C003: 2, C004: 6, C005: 5
- **21-escala-n100-m5-dispersas.txt**: C001: 21, C002: 52, C003: 22, C004: 52, C005: 46
- **22-escala-n1000-m5-dispersas.txt**: C001: 214, C002: 514, C003: 213, C004: 514, C005: 462
