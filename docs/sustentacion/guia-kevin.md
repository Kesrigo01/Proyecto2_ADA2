# Guía de sustentación: Kevin (issue #13)

Cubre solo lo que me tocó hacer y lo que debo saber explicar:

| Issue | Qué hice | Dónde está |
| --- | --- | --- |
| #2 | Casos extraños y particulares | `docs/casos_limite.md`, `docs/verificar_casos.py` |
| #3 | Modelo MiniZinc de referencia | `minizinc/concierto.mzn`, `minizinc/datos/` |
| #5 | Generador de código MiniZinc | `app/generador.py` |
| #8 | Ejecutar las pruebas y registrar resultados | `tests/ejecutar_pruebas.py`, `docs/resultados_pruebas*.md` |
| #10 | Informe: modelo e implementación | `informe/secciones/modelo.tex`, `implementacion.tex` |
| #12 | Informe: conclusiones y PDF final | `informe/secciones/conclusiones.tex`, `informe/main.pdf` |

El criterio de equidad lo definió Pablo en la #1 (`docs/modelo-formal.md`). Lo debo conocer porque el modelo lo implementa, pero la decisión se tomó entre los dos.

---

## 1. Explicación en un minuto (guion)

> El problema es ubicar un concierto en una cuadrícula de N por N km, en una intersección entera que no sea una ciudad y que no favorezca a unas ciudades sobre otras, con distancia Manhattan.
>
> «No favorecer» no tiene una definición única, así que comparamos cuatro criterios y adoptamos uno lexicográfico: primero minimizar la distancia máxima D, luego la diferencia entre la mayor y la menor distancia Δ, luego la suma S, y al final x e y para que el resultado sea reproducible.
>
> La aplicación no resuelve nada. Valida la entrada y genera un programa MiniZinc con los datos y el modelo. El modelo tiene dos variables de decisión, x e y, una restricción que prohíbe caer sobre una ciudad y un objetivo que codifica el orden lexicográfico con pesos.
>
> Yo escribí el modelo, el generador, el análisis de casos límite, la ejecución de las pruebas y la parte del informe sobre modelo, implementación y conclusiones.

## 2. El modelo MiniZinc (#3)

**Datos.** `N`, `M`, y tres arreglos: `nombre`, `cx`, `cy`. Tres `assert` validan `N ≥ 0`, `M ≥ 1` y que las coordenadas estén en `[0, N]`.

**Variables.** `x`, `y` en `0..N` y un arreglo `d[i]` en `0..2N`. Derivadas: `dmax = max(d)`, `dmin = min(d)`, `desbalance = dmax − dmin`, `suma = sum(d)`.

**Restricciones.**
- No caer sobre una ciudad: `x != cx[i] \/ y != cy[i]` para cada ciudad. Es equivalente a `d[i] ≥ 1`.
- Distancia: `d[i] = abs(x − cx[i]) + abs(y − cy[i])`.

**Infactibilidad.** Si las (N+1)² intersecciones están ocupadas, no hay valores para `x` e `y` y MiniZinc responde `UNSATISFIABLE`. No hace falta código especial.

**Objetivo.** MiniZinc minimiza una sola expresión, así que el orden lexicográfico se codifica con pesos:

    Z = ((D·R + Δ)·K_S + S)·K_P + (x·(N+1) + y)
    R = 2N+1,  K_S = 2NM+1,  K_P = (N+1)²

Cada nivel se multiplica por el rango completo de los niveles de abajo. Por eso una mejora en un nivel superior siempre pesa más que cualquier empeoramiento en los inferiores.

**Límite de 32 bits.** Gecode y Chuffed usan enteros de 32 bits. `Z` los supera cuando N y M crecen (con N=100 y M=5 llega a unos 4×10¹¹). El modelo incluye los niveles por prioridad mientras quepan: primero D y Δ, luego S, luego la posición. Los que no caben se omiten. Una búsqueda `int_search([x, y], input_order, indomain_min)` prueba primero valores pequeños, así que entre los óptimos encuentra el de menor x y luego menor y. La salida imprime «Niveles del objetivo» para saber cuáles entraron.

**Qué NO debo afirmar.** Que el modelo siempre da el mínimo de S o el desempate exacto por posición. Con entradas grandes (aprox. N³·M > 2,7×10⁸) no lo garantiza.

### Preguntas probables

**¿Por qué una sola expresión y no varios objetivos?** `solve` minimiza una expresión. Resolver en etapas obligaría a varias ejecuciones, y el código debe pegarse y correr en una sola, con cualquier solucionador.

**¿Por qué los pesos son esos?** Cada peso es el número de valores posibles de los niveles inferiores. D y Δ van de 0 a 2N (R = 2N+1 valores), S va de 0 a 2NM, y hay (N+1)² posiciones.

**¿Qué pasa si el modelo tiene una sola ciudad?** D = Δ = S = d₁. El óptimo es un vecino libre a distancia 1 (caso 14: (1,2), porque entre los cuatro vecinos gana el menor x).

**¿Por qué `abs` y no variables binarias?** `abs` es una función nativa de MiniZinc y los solucionadores que usamos la soportan. Las variables binarias solo harían falta para un modelo lineal entero puro, que no necesitamos (`docs/modelo-formal.md` describe esa alternativa).

**¿Por qué puede fallar en Gecode?** Por el límite de 32 bits del objetivo. Con la primera versión, Gecode no compilaba con N ≥ 100 y Chuffed respondía mal sin avisar. Se arregló incluyendo solo los niveles que caben.

## 3. Por qué el concierto queda en ese punto (lo más probable que pregunten)

### Ejemplo N = 12 (enunciado)

Ciudades: Palmira (2,3), Cali (10,2), Buga (11,0), Tulua (0,3), RioFrio (1,2). Resultado: **(5,1)**, D=7, Δ=2, S=30.

Distancias de (5,1): Palmira 5, Cali 6, Buga 7, Tulua 7, RioFrio 5.

- **Por qué D no baja de 7.** Buga y Tulua están a 11 + 3 = 14 km entre sí. Por la desigualdad triangular, cualquier punto está a al menos 7 km de una de las dos.
- **Por qué (5,1) y no (6,2).** Ambos tienen D=7. (6,2) tiene distancias 5, 4, 7, 7, 5, o sea Δ=3 y S=28. (5,1) tiene Δ=2 y S=30. Gana (5,1) porque Δ va antes que S. Es la decisión más discutible: pagamos 2 km más de total por 1 km menos de brecha.
- **Por qué está libre.** Ninguna ciudad está en (5,1).

### Ejemplo N = 10 (Cuadro 1)

La Unión (1,9), Cali (3,9), Tuluá (2,7), San Pedro (1,4). Resultado: **(1,7)**, D=4, Δ=3, S=10. Distancias: 2, 4, 1, 3.

- **D no baja de 4.** Cali y San Pedro están a 2 + 5 = 7 km entre sí, y 7/2 redondeado hacia arriba es 4.
- **Empate con (1,8).** (1,8) tiene distancias 1, 3, 2, 4, o sea D=4, Δ=3 y S=10, igual que (1,7). Desempata el menor y: (1,7).
- **Brecha mínima.** 3 km, según la enumeración de `tests/casos/README.md`.

### Si piden explicar otro punto cualquiera

Se sigue siempre el mismo orden:
1. Calcular las distancias a cada ciudad.
2. Obtener D, Δ y S.
3. Comparar con los vecinos: ¿hay otro punto libre con menor D? ¿Con el mismo D y menor Δ? ¿Con igual D y Δ y menor S? ¿Con todo igual y menor (x, y)?

## 4. Casos extraños y particulares (#2)

Analicé los casos con una enumeración por fuerza bruta de toda la cuadrícula (`docs/verificar_casos.py`). El documento evalúa cada caso con tres criterios candidatos (minimax, suma, rango) y se escribió antes de fijar el criterio final. Los resultados con el criterio adoptado están en `tests/casos/esperados.md`.

| Caso | Resultado con el criterio adoptado | Razón |
| --- | --- | --- |
| Una ciudad interior (N=4, caso 14) | (1,2), D=1 | La mediana es la propia ciudad y está prohibida. Los cuatro vecinos empatan y decide el menor x. |
| Una ciudad en esquina (caso 15) | (0,1), D=1 | Solo hay dos vecinos dentro de la cuadrícula. |
| Cuadrícula llena (N=1, M=4, caso 18) | Infactible | No queda ninguna intersección libre. |
| Casi llena (N=1, M=3, caso 19) | (1,1), D=2, Δ=1, S=4 | Solo hay una casilla libre, así que la solución está forzada. |
| Esquinas opuestas (N=4, caso 11) | (0,4), D=4, Δ=0, S=8 | La suma es 8 en todo el rectángulo, así que no discrimina. Los cinco puntos de x+y=4 empatan en D y Δ. Decide el menor x. |
| Dos ciudades adyacentes (caso 12) | (0,1), D=2, Δ=1, S=3 | Un punto a 1 km de ambas tendría que ser una de ellas. Además, sus distancias tienen distinta paridad, así que Δ ≥ 1. |
| Colineales, mediana ocupada (N=6, caso 06) | (2,3), D=3, Δ=2, S=5 | La mediana (3,3) es una ciudad. Se pasa a un vecino. |
| Colineales, mediana libre, M par (caso 13) | (3,3), D=2, Δ=0, S=4 | Con M par hay un intervalo de medianas y minimax elige el centro. |
| Simétricas en cruz (caso 09) | (2,2), D=2, Δ=0, S=8 | El centro es el único punto equidistante. |
| Ciudades duplicadas | El parser las rechaza | Una duplicada pesaría doble en la suma sin que el usuario lo vea. |

### Preguntas probables

**¿Por qué la mediana suele caer sobre una ciudad?** La suma se separa por ejes, y cada eje se minimiza en su mediana. Con M impar cada mediana es la coordenada de una ciudad. Si coinciden en la misma ciudad, el mínimo cae sobre ella. Por eso el enunciado prohíbe esa casilla y el modelo la excluye.

**¿M par frente a impar?** Con M impar hay una sola mediana por eje. Con M par, cualquier entero entre las dos medianas centrales minimiza ese eje y se forma un rectángulo de empates en la suma.

**¿Qué pasa con M=1?** El mejor punto es un vecino a distancia 1. Con el criterio «solo Δ» no se distingue nada, porque Δ vale 0 en todos los puntos.

**¿Qué pasa con N grande?** El tiempo casi no crece con N con Gecode (11 ms con N=2000, según el análisis de Pablo), porque el solucionador propaga restricciones y no recorre la cuadrícula.

**¿Hay casos en que no se pueda ser equitativo?** Sí. La igualdad exacta (Δ=0) solo aparece en configuraciones simétricas. Con ciudades en malla o colineales, la brecha se acerca al máximo.

## 5. El generador (#5)

**Qué hace.** `generar_minizinc(n, ciudades)` recibe N y una lista de `(nombre, x, y)` ya validada y devuelve un texto con dos partes: los datos (`N`, `M`, `nombre`, `cx`, `cy`) y el modelo de `minizinc/concierto.mzn`. El texto se pega en el IDE sin cambios.

**Detalles que me pueden preguntar**
- **Nombres:** se escapan las comillas y las barras invertidas, y los saltos de línea se reemplazan por espacio, para que el literal sea válido en MiniZinc.
- **Por qué no resuelve:** el enunciado lo prohíbe. Generar el código exige entender el modelo.
- **Adaptador:** `app/__main__.py` convierte la `Instancia` del parser a la firma del generador. La interfaz recibe el parser y el generador por inyección, así que no depende de ellos.
- **Verificación:** ejecuté el código generado en 20 entradas y coincidió con el modelo escrito a mano. Luego se ejecutó en los 24 casos de prueba.

**Pregunta probable: ¿cómo sabes que el código generado es el mismo modelo?** Porque el generador no reescribe el modelo: lee `concierto.mzn` y le antepone los datos. Solo cambian los datos.

## 6. Pruebas y resultados (#8)

**Qué hace `tests/ejecutar_pruebas.py`.** Para cada archivo de `tests/casos/`: lo parsea con la app, genera el código, lo ejecuta con MiniZinc, lee la salida y la compara con la enumeración de `tests/casos/esperados.py`. Repite 3 veces y reporta la mediana. Escribe `docs/resultados_pruebas_<solver>.md`.

**Resultados.** Los 24 casos coinciden con Gecode, CP-SAT y Chuffed. Gecode resuelve todos en menos de 0,05 s. CP-SAT tarda 4 s en el caso 25 (N=100, M=500).

**Hallazgo.** Con la primera versión del objetivo, Gecode no compilaba los casos 21 a 25 por desbordar 32 bits. Eso rompía el requisito de que el código se pueda pegar y ejecutar. Lo corregí incluyendo solo los niveles que caben y volví a ejecutar todo.

**Casos con niveles omitidos (21 a 25).** El script no exige la misma posición. Acepta el resultado si la posición está libre, sus métricas recalculadas son correctas y los niveles que entraron igualan a los esperados.

**Verificación a mano.** Casos 06, 09, 11, 12, 18 y 19. Ejemplo, caso 09: las ciudades están en (0,2), (4,2), (2,0) y (2,4); en (2,2) todas están a 2 km, y ningún punto baja de 2 porque dos ciudades opuestas están a 4 km.

### Preguntas probables

**¿Por qué comparar contra una enumeración y no contra otro solucionador?** Porque un error del modelo o de un solucionador pasaría desapercibido si solo comparo solucionadores entre sí. Con la primera versión, Chuffed respondía «insatisfacible» sin avisar.

**¿Por qué CP-SAT tarda más que Gecode?** No lo sé con certeza. Es una observación de las ejecuciones, y parte de la diferencia puede deberse a que Gecode omite niveles del objetivo en los casos grandes. No debo dar una causa que no medí.

**¿Qué mide el tiempo?** El `solveTime` que reporta MiniZinc. El tiempo total incluye la compilación a FlatZinc (entre 0,1 y 0,2 s).

## 7. Informe: modelo, implementación y conclusiones (#10, #12)

**Modelo (sección II).** Conjuntos y parámetros, variables, distancias, los cuatro criterios de equidad, el criterio adoptado, por qué la mediana cae sobre una ciudad y una tabla de casos particulares.

**Implementación (sección III).** Arquitectura de tres módulos (parser, generador, interfaz), validaciones del parser, el modelo con su objetivo y el límite de 32 bits, el generador y la interfaz.

**Conclusiones (sección VI).**
- **Equidad:** la brecha depende de la geometría. Con dos grupos opuestos, Δ/D = 0,16. Con malla o colineales, 0,98 o más. Con M grande el segundo nivel deja de discriminar.
- **Precio de Δ antes que S:** 2 km más de total en el caso 01.
- **Sesgo del desempate:** favorece siempre la esquina inferior izquierda.
- **Limitaciones:** 32 bits (58 de 75 instancias exactas, suma hasta 11,5 % por encima), ciudades con el mismo peso, tiempo creciente con M, la app no verifica el resultado.
- **Trabajo futuro:** resolver en dos etapas para evitar el límite, ponderar ciudades, aceptar una tolerancia de brecha.

### Preguntas probables

**¿Qué aprendieron del modelado?** Que hay que decidir qué significa «equitativo» antes de escribir restricciones, y que un modelo puede verse correcto y fallar según el solucionador. Lo detectamos porque comparamos con una enumeración independiente.

**¿Cómo se podría resolver el límite de 32 bits?** En dos etapas: minimizar D, fijar ese valor y minimizar Δ y S por separado. Así ningún objetivo combina los cuatro rangos. No está implementado.

**¿Por qué Δ antes que S?** Porque el enunciado pide no favorecer a una ciudad más que a otra antes que minimizar el total. Pagar kilómetros por reducir la brecha es coherente con eso, pero es una decisión de criterio, no una verdad.

## 8. Qué NO decir

- Que la aplicación resuelve el problema. Solo genera código.
- Que el modelo siempre minimiza la suma. En entradas grandes la omite del objetivo.
- Que el criterio garantiza igualdad. Garantiza el mejor punto disponible, y la brecha depende de la entrada.
- Que CP-SAT es más lento «porque» algo concreto. No lo medí.

## 9. Datos que conviene tener a mano

| Dato | Valor |
| --- | --- |
| Ejemplo N=12 | (5,1), D=7, Δ=2, S=30 |
| Alternativa N=12 | (6,2), D=7, Δ=3, S=28 |
| Ejemplo N=10 | (1,7), D=4, Δ=3, S=10 |
| Casos de prueba | 24 |
| Solucionadores | Gecode 6.6.0, Chuffed 0.14.0, CP-SAT 9.15 |
| MiniZinc | 2.11.0 |
| Límite de enteros | 32 bits (Gecode y Chuffed) |
| Umbral aproximado de omisión de S | N³·M > 2,7×10⁸ |
| Caso más pesado | 25: N=100, M=500 |

## 10. Cómo practicar

1. Ejecutar la aplicación con `python3 -m app` (necesita `tkinter`) o llamar a `generar_minizinc` desde Python.
2. Pegar el resultado en MiniZinc y revisar la salida.
3. Elegir un caso de `tests/casos/` y calcular a mano las distancias de la salida. Explicar en voz alta por qué ese punto gana.
4. Repetir con Pablo el simulacro de preguntas que pide la issue #13, cruzando las preguntas de las dos guías.
