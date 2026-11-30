# Casos de prueba del concierto

Cada archivo contiene N, M y las M líneas con nombre y coordenadas. Los nombres identifican ciudades del Valle del Cauca en los casos pequeños y las coordenadas representan la cuadrícula del problema. Los casos 01 y 02 reproducen los ejemplos del enunciado.

El objetivo minimiza `(D, Δ, S, x, y)` en ese orden. D es la mayor distancia Manhattan, Δ es la diferencia entre la mayor y la menor, y S es la suma. Todas se expresan en kilómetros. La [tabla de resultados generada](esperados.md) registra el punto y las métricas. La infactibilidad significa que todas las casillas están ocupadas. La variante del #2 con coordenadas duplicadas se excluyó por la restricción de posiciones únicas, y la de N=0 porque la aplicación exige N ≥ 1 (la infactibilidad se prueba con el caso 18).

## Inventario

| Archivo | N | M | Naturaleza | Qué observar | Resultado esperado |
| --- | ---: | ---: | --- | --- | --- |
| [01-enunciado-n12.txt](01-enunciado-n12.txt) | 12 | 5 | Ejemplo del enunciado | Comparar (5, 1) con (6, 2). Con el mismo D, la menor brecha gana aunque la suma suba de 28 a 30. | (5, 1), D=7, Δ=2, S=30 |
| [02-enunciado-n10.txt](02-enunciado-n10.txt) | 10 | 4 | Ejemplo del enunciado | Probar nombres compuestos y el desempate por y entre (1, 7) y (1, 8). La brecha mínima es 3 km. | (1, 7), D=4, Δ=3, S=10 |
| [03-dispersas.txt](03-dispersas.txt) | 15 | 6 | Dispersas | Observar cuánto difieren los trayectos al minimizar el peor, incluso con terreno libre alrededor. | (7, 9), D=12, Δ=9, S=56 |
| [04-agrupadas-en-rincon.txt](04-agrupadas-en-rincon.txt) | 6 | 3 | Agrupadas en un rincón | Ver cómo el grupo lleva el óptimo a una casilla vecina al rincón. Comparar su D con el caso 05. | (1, 1), D=2, Δ=1, S=4 |
| [05-dos-grupos-lejanos.txt](05-dos-grupos-lejanos.txt) | 20 | 6 | Dos grupos lejanos | Observar un D alto con brecha pequeña y comprobar el desempate entre posibles ubicaciones intermedias. | (2, 17), D=18, Δ=2, S=102 |
| [06-colineales-horizontal-mediana-ocupada.txt](06-colineales-horizontal-mediana-ocupada.txt) | 6 | 3 | Colineales horizontales, mediana ocupada | Comparar con el caso 13. Al agregar la ciudad central se excluye la mediana y aumenta D. Entre los puntos con igual D y Δ decide S. | (2, 3), D=3, Δ=2, S=5 |
| [07-colineales-vertical-en-borde.txt](07-colineales-vertical-en-borde.txt) | 6 | 3 | Colineales verticales en el borde | Comprobar que mover el concierto una casilla hacia el interior permite evitar la ciudad central. | (1, 3), D=2, Δ=1, S=5 |
| [08-colineales-diagonal.txt](08-colineales-diagonal.txt) | 6 | 3 | Colineales diagonales | Comprobar que la geometría Manhattan permite un óptimo equidistante fuera de la recta. | (1, 5), D=4, Δ=0, S=12 |
| [09-simetricas-en-cruz.txt](09-simetricas-en-cruz.txt) | 4 | 4 | Simétricas en cruz | Comprobar que el centro es el único óptimo y que las cuatro distancias coinciden. | (2, 2), D=2, Δ=0, S=8 |
| [10-cuatro-esquinas.txt](10-cuatro-esquinas.txt) | 5 | 4 | Cuatro esquinas | Con N impar, observar cuatro puntos centrales con las mismas métricas y una brecha positiva. | (2, 2), D=6, Δ=2, S=20 |
| [11-esquinas-opuestas-muchos-empates.txt](11-esquinas-opuestas-muchos-empates.txt) | 4 | 2 | Esquinas opuestas | Verificar que los cinco puntos de la antidiagonal empatan y que el menor x decide. | (0, 4), D=4, Δ=0, S=8 |
| [12-dos-ciudades-adyacentes.txt](12-dos-ciudades-adyacentes.txt) | 4 | 2 | Dos ciudades adyacentes | Comprobar que sus distancias tienen distinta paridad para cualquier casilla. Se obtiene Δ=1. | (0, 1), D=2, Δ=1, S=3 |
| [13-colineales-horizontal-mediana-libre.txt](13-colineales-horizontal-mediana-libre.txt) | 6 | 2 | Colineales horizontales, mediana libre | Con M par, la suma tiene un intervalo de medianas. El minimax elige su centro. | (3, 3), D=2, Δ=0, S=4 |
| [14-una-ciudad-interior.txt](14-una-ciudad-interior.txt) | 4 | 1 | Una ciudad interior | Comprobar que los cuatro vecinos empatan y que Δ=0 en cualquier casilla libre. | (1, 2), D=1, Δ=0, S=1 |
| [15-una-ciudad-en-esquina.txt](15-una-ciudad-en-esquina.txt) | 4 | 1 | Una ciudad en esquina | Comparar con el caso 14. El borde reduce de cuatro a dos los vecinos óptimos. | (0, 1), D=1, Δ=0, S=1 |
| [16-una-ciudad-n1.txt](16-una-ciudad-n1.txt) | 1 | 1 | Una ciudad con N=1 | Comprobar el desempate por x cuando solo quedan tres casillas libres. | (0, 1), D=1, Δ=0, S=1 |
| [18-cuadricula-llena-n1.txt](18-cuadricula-llena-n1.txt) | 1 | 4 | Cuadrícula totalmente ocupada | Verificar la infactibilidad con una entrada válida de cuatro ciudades distintas. | infactible |
| [19-cuadricula-casi-llena-n1.txt](19-cuadricula-casi-llena-n1.txt) | 1 | 3 | Cuadrícula casi llena | Comprobar que la única casilla libre determina la solución. | (1, 1), D=2, Δ=1, S=4 |
| [20-escala-n10-m5-dispersas.txt](20-escala-n10-m5-dispersas.txt) | 10 | 5 | Dispersas, serie de N | Medir el tiempo con la cuadrícula más pequeña de la serie y cinco ciudades. | (4, 3), D=6, Δ=4, S=22 |
| [21-escala-n100-m5-dispersas.txt](21-escala-n100-m5-dispersas.txt) | 100 | 5 | Dispersas, referencia común | Usar esta instancia como referencia de ambas series. | (37, 31), D=52, Δ=31, S=193 |
| [22-escala-n1000-m5-dispersas.txt](22-escala-n1000-m5-dispersas.txt) | 1000 | 5 | Dispersas, serie de N | Medir el efecto de ampliar el dominio a 1 002 001 casillas con las mismas cinco posiciones relativas aproximadas. | (377, 312), D=514, Δ=301, S=1917 |
| [23-escala-n100-m20-dispersas.txt](23-escala-n100-m20-dispersas.txt) | 100 | 20 | Dispersas, serie de M | Medir el efecto de agregar 15 ciudades con el mismo dominio y conservar las cinco iniciales. | (53, 32), D=73, Δ=68, S=956 |
| [24-escala-n100-m100-dispersas.txt](24-escala-n100-m100-dispersas.txt) | 100 | 100 | Dispersas, serie de M | Comparar el tiempo y las métricas al ampliar el prefijo a cien ciudades. | (53, 53), D=94, Δ=84, S=5316 |
| [25-escala-n100-m500-dispersas.txt](25-escala-n100-m500-dispersas.txt) | 100 | 500 | Dispersas, mayor densidad de la serie de M | Comparar con el caso 24. D permanece en 94 km mientras aumenta la brecha. | (50, 50), D=94, Δ=91, S=25993 |

## Series para medir tiempos en MiniZinc

- **N variable** en los casos 20–22, con N de 10, 100 y 1000 y M fijo en 5. El generador escala las mismas posiciones normalizadas a cada cuadrícula.
- **M variable** en los casos 21 y 23–25, con M de 5, 20, 100 y 500 y N fijo en 100. Cada instancia conserva las ciudades de la anterior y agrega nuevas posiciones.

Para comparar los tiempos, usa el mismo solver y la misma configuración en las dos series. Registra el punto junto con D, Δ y S para distinguir el tiempo de resolución de los cambios en la solución.

## Regeneración

Desde la raíz del repositorio, con Python 3 y la biblioteca estándar:

```sh
python3 tests/casos/generar_grandes.py
python3 tests/casos/esperados.py
```

El primer comando vuelve a escribir las seis entradas de escala con semilla 7. El segundo enumera las casillas libres de cada entrada y actualiza `esperados.md`. Si un caso llega a 30 s de enumeración, se registra «se obtiene en MiniZinc (#8)». Si cambias una entrada, actualiza también su fila en este inventario.

## Comprobaciones a mano

- **06.** Las dos ciudades extremas distan 4 km. El único punto a distancia máxima 2 es la mediana ocupada (3, 3). Con D=3 quedan sus cuatro vecinos. Todos tienen Δ=2. Los horizontales suman 5 y los verticales suman 7. El menor x da (2, 3).
- **11.** Las dos distancias son x+y y 8−x−y. Su máximo es al menos 4, con igualdad justo cuando x+y=4. En esas cinco casillas libres, Δ=0 y S=8. El menor x da (0, 4).
- **19.** La única casilla libre es (1, 1). Sus distancias a las tres ciudades son 2, 1 y 1, así que D=2, Δ=1 y S=4.
