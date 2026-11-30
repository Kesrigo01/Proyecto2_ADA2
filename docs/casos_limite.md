# Issue #2: Casos extraños y particulares

## Supuestos

- Cuadrícula con intersecciones (x, y) enteras, 0 ≤ x, y ≤ N. Hay (N+1)² intersecciones.
- Distancia Manhattan: d = |x − xᵢ| + |y − yᵢ|.
- La nueva ubicación no puede coincidir con ninguna ciudad.
- La función objetivo aún no está acordada (issue #1). Por eso cada caso se evaluó con tres candidatas:
  - **Minimax**: minimizar la distancia máxima.
  - **Suma**: minimizar la suma de distancias (mediana).
  - **Rango**: minimizar max − min de las distancias.
- Todos los resultados de este documento se verificaron por fuerza bruta sobre toda la cuadrícula (script en `docs/verificar_casos.py`).

Los empates se listan completos. Si el modelo devuelve solo una solución, cualquiera de las listadas es correcta.

## Tabla caso → resultado esperado → justificación

| # | Caso | Resultado esperado | Justificación |
|---|------|--------------------|---------------|
| 1 | M = 1, ciudad en (2,2), N = 4 | Minimax y suma: óptimo 1, en (1,2), (2,1), (2,3), (3,2). Rango: óptimo 0 en 24 puntos (cualquiera). | Con una ciudad, la mediana es la propia ciudad (distancia 0), pero está prohibida. El mejor punto es un vecino a distancia 1. Con **rango** hay una sola distancia, así que max − min = 0 siempre: el objetivo no distingue nada. |
| 2 | M = 1, ciudad en esquina (0,0), N = 4 | Minimax y suma: óptimo 1, en (0,1) y (1,0). | Una esquina solo tiene 2 vecinos dentro de la cuadrícula (en el centro hay 4). |
| 3 | M = 1, N = 1 | Óptimo 1, en (0,1) y (1,0) (ciudad en (0,0)). | Quedan 3 puntos libres, y (1,1) está a distancia 2. |
| 4 | M = 1, N = 0 | Infactible. | Solo existe 1 intersección y está ocupada. Es el caso M = (N+1)² con N = 0. |
| 5 | M = 2, ciudades en esquinas opuestas (0,0) y (4,4), N = 4 | Minimax: óptimo 4, en la antidiagonal (0,4), (1,3), (2,2), (3,1), (4,0). Suma: óptimo 8 en 23 puntos. Rango: óptimo 0, en la antidiagonal. | La suma Manhattan entre dos puntos es constante en todo el rectángulo que los une (8), así que la suma no discrimina. Minimax y rango sí eligen los puntos equidistantes. |
| 6 | M = 2, ciudades adyacentes (1,1) y (1,2), N = 4 | Minimax: óptimo 2. Suma: óptimo 3. Ambos en (0,1), (0,2), (1,0), (1,3), (2,1), (2,2). | La suma y el minimax coinciden aquí. No hay punto a distancia 1 de ambas ciudades. |
| 7 | Ciudades colineales (1,3), (3,3), (5,3), N = 6 | Minimax: óptimo 3, en (2,3), (3,2), (3,4), (4,3). Suma: óptimo 5, en (2,3) y (4,3). | La mediana (3,3) es una ciudad y está prohibida. En una línea, la suma se minimiza en los puntos adyacentes a la mediana sobre la misma línea. Minimax admite además los puntos perpendiculares (3,2) y (3,4). |
| 8 | Todas en una esquina: (0,0), (0,1), (1,0), N = 6 | Minimax: óptimo 2. Suma: óptimo 4. Ambos solo en (1,1). | Es el único punto cercano libre. Rango admite 1 como óptimo en 36 puntos. |
| 9 | Todas en el borde: (0,2), (0,3), (0,4), N = 6 | Minimax: óptimo 2. Suma: óptimo 5. Ambos solo en (1,3). | La mediana (0,3) está prohibida. El vecino interior (1,3) queda a 2 de los extremos y a 1 del centro. |
| 10 | Ciudades duplicadas: (2,2), (2,2), (0,0), N = 4 | Minimax: óptimo 2, en (0,2), (1,1), (2,0). Suma: óptimo 5, en (1,2) y (2,1). | Una duplicada **no cambia el minimax** (el máximo no depende de la repetición). En la **suma** actúa como peso doble y atrae el óptimo hacia ella. La entrada del issue #4 rechaza duplicados. Si el parser los rechaza, este caso no llega al modelo. Si se aceptan, hay que decidir cómo contarlos. **Recomendación:** rechazarlos con error claro. |
| 11 | M = (N+1)² (todas ocupadas), p. ej. N = 1, M = 4 | Infactible (`unsatisfiable`). | No queda ninguna intersección libre. El modelo debe devolver un mensaje de infactibilidad, no un error. |
| 12 | M = (N+1)² − 1 (queda un solo punto libre), p. ej. N = 1, M = 3 | Solución única en el punto libre (1,1). Minimax 2, suma 4. | Factible, pero la solución está forzada y no hay empate posible. |
| 13 | Empates entre óptimos: M = 4 simétrico (0,2), (4,2), (2,0), (2,4), N = 4 | Solución única (2,2) con minimax 2, suma 8, rango 0. | Aquí **no** hay empate: el centro es único. Los empates aparecen en los casos 1, 2, 5, 7 y 14. |
| 14 | M par frente a impar, N = 6: {(1,3),(5,3)} frente a {(1,3),(5,3),(3,3)} | M par: minimax óptimo 2 en (3,3). Suma óptima 4 en (2,3), (3,3), (4,3). M impar: minimax óptimo 3 en (2,3), (3,2), (3,4), (4,3). Suma óptima 5 en (2,3), (4,3). | Con M par, la suma tiene una **región** de medianas (cualquier punto entre las dos medianas). Con M impar la mediana es una ciudad y se prohíbe, así que la solución se desplaza a un vecino. Hay empates en ambos. |
| 15 | N pequeño | Con N = 1 hay 4 intersecciones, así que M ≤ 3 para ser factible. Los casos 3, 4, 11 y 12 salen de aquí. | Es el caso donde la infactibilidad es más probable. |
| 16 | N grande | Correcto, pero el tiempo de resolución crece con (N+1)². | Hay que medirlo en el issue #8. Con dominio [0, N] el solver enumera hasta (N+1)² puntos. |

## Observaciones para el modelo (issue #1 y #3)

1. **El rango (max − min) no sirve solo como objetivo.** En el caso 1 devuelve 24 puntos óptimos, todos con rango 0. No favorece cercanía. Si se usa, necesita un criterio secundario (por ejemplo, minimizar la suma sujeta a un rango).
2. **La suma ignora la equidad.** En el caso 5, 23 puntos empatan, incluidos los pegados a una de las dos ciudades.
3. **El minimax ofrece el mejor equilibrio** entre equidad y cercanía, pero puede tener muchos empates (casos 1, 5, 7).
4. **Recomendación:** minimizar el máximo y desempatar con la suma. En MiniZinc se codifica con un objetivo combinado, por ejemplo `solve minimize maxd * K + suma` con `K > máxima suma posible`. Esto da una solución más estable y reproducible entre ejecuciones.
5. **Infactibilidad:** M = (N+1)² es el único caso en que las restricciones `(x,y) ≠ (xᵢ,yᵢ)` dejan el dominio vacío. Si hay duplicados, la condición debe contar posiciones **distintas**.
6. **Por qué la mediana cae sobre una ciudad:** con M impar y ciudades colineales (caso 7), la mediana coincide con una ciudad. Es el motivo de la restricción de no ocupación.
