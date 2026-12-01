# Análisis de las pruebas (issue #9)

Este documento interpreta cómo cambian la solución y el tiempo de resolución según el
tamaño (N, M) y la naturaleza de la entrada, si el criterio de equidad se cumple y qué
ocurre en los casos límite. Se apoya en dos fuentes:

- **Los 24 casos fijos de `tests/casos/`** (#7), ejecutados en el #8 con Gecode, Chuffed y
  CP-SAT ([resultados_pruebas.md](../resultados_pruebas.md)). Los 24 coinciden con la
  enumeración exhaustiva en los tres solvers.
- **Cuatro experimentos nuevos** con familias de instancias que aíslan un factor a la
  vez ([experimentos.py](experimentos.py)). Las tablas completas están en
  [tablas.md](tablas.md) y los datos crudos en [datos/](datos/).

Todas las instancias siguen el mismo camino que la aplicación: `parser` → `generador` →
código MiniZinc → solver. Cada resultado se compara con el óptimo de `(D, Δ, S, x, y)`
obtenido por enumeración de toda la cuadrícula en Python, que no depende del modelo.

**Entorno.** MiniZinc 2.11.0 con Gecode 6.6.0, Chuffed 0.14.0 y OR-Tools CP-SAT 9.15
(paquete oficial), Python 3.14, Intel Core i5-11400H. Los tiempos son el `solveTime` de
MiniZinc (mediana de 3 corridas) y no incluyen la compilación a FlatZinc, que cuesta
≈ 0,1–0,2 s en todas las instancias y domina el tiempo total que percibe el usuario.

Reproducir, desde la raíz del repositorio:

```sh
python3 docs/analisis/experimentos.py      # ~10 min; escribe docs/analisis/datos/*.csv
python3 docs/analisis/resumir.py           # regenera docs/analisis/tablas.md
```

## 1. Resumen

1. **El modelo es correcto mientras el objetivo cabe en 32 bits.** En los 24 casos fijos
   (en 22 el objetivo incluye S; en los casos 22 y 25 no, y aun así coinciden) y en las 75
   instancias aleatorias donde el objetivo incluye D, Δ y S, la ubicación es exactamente
   la del criterio, con los tres solvers.
2. **Cuando no cabe, la equidad se conserva pero el total de kilómetros no.** Si N³·M
   supera ≈ 2,7·10⁸, el modelo omite S del objetivo para compilar en Gecode y Chuffed.
   En esos casos D y Δ siguen siendo óptimos en el 100 % de las instancias, pero la
   ubicación coincide solo en 58 de 75 (77 %) y S excede el mínimo hasta en un 11,5 %.
3. **N casi no afecta el tiempo; M sí.** Multiplicar N por 200 (10 → 2000) lleva Gecode de
   0,000 a 0,011 s. Multiplicar M por 40 (5 → 200) lleva Chuffed de 0,016 a 5,7 s y
   CP-SAT de 0,041 a 4,3 s. El solver no recorre las (N+1)² casillas: la propagación de
   `abs` y `max` acota x e y. En cambio, cada ciudad agrega restricciones y variables.
4. **La distribución determina cuánta equidad es alcanzable.** Con ciudades que llenan el
   interior, siempre queda una ciudad a 1 km del óptimo y Δ ≈ D: el desempate por brecha
   deja de discriminar y el criterio se comporta como minimax. Con grupos separados o
   ciudades solo en el borde, Δ/D baja a 0,16–0,50 y la brecha sí elige la ubicación.

## 2. Corrección y el límite de 32 bits

El criterio `(D, Δ, S, x, y)` se codifica como una sola suma con pesos (ver
`minizinc/concierto.mzn`). Su valor máximo crece como ≈ 16·N⁵·M y Gecode y Chuffed solo
manejan enteros de 32 bits (≈ 2,1·10⁹). El modelo del #3 incluye los niveles por
prioridad mientras quepan y deja la posición a una búsqueda que prueba x e y crecientes.

| Niveles en el objetivo | Cuándo (aprox.) | Resultado medido |
| --- | --- | --- |
| D, Δ, S y posición | N⁵·M ≲ 2,7·10⁸ | Exacto en todos los casos (01–20, series con N ≤ 25). |
| D, Δ y S | N³·M ≲ 2,7·10⁸ | Exacto en todos los casos (75/75 aleatorias, series con N ≤ 250 o M ≤ 200). |
| D y Δ | N³·M ≳ 2,7·10⁸ | D y Δ óptimos siempre (75/75); ubicación exacta en 58/75; S hasta 11,5 % mayor. |

**Omitir la posición no cuesta nada.** Con S en el objetivo, la búsqueda en profundidad
que prueba x y luego y crecientes encuentra primero, entre los óptimos de la suma con
pesos, el de menor (x, y): es exactamente el desempate del criterio. Por eso las 75
instancias de la tabla D con niveles `D · Δ · S` dan la ubicación exacta.

**Omitir S sí cuesta.** Sin S, la búsqueda elige el punto de menor x entre los que
empatan en (D, Δ), que no tiene por qué ser el de menor suma. En la serie de N (tabla A),
desde N = 500 el modelo elige (57, 175) en lugar de (107, 225) y la suma sube de 1575 a
1675 km (+6,3 %); la proporción se mantiene en N = 1000 y 2000 porque la instancia es la
misma escalada. En la serie de M (tabla B) el exceso es pequeño porque, con
cientos de ciudades, los puntos que empatan en (D, Δ) están muy juntos (+0,1–0,2 %).

**Interpretación.** El truncamiento respeta la jerarquía de la definición de «favorecer»:
la garantía de que ninguna ciudad quede más lejos de lo necesario (D) y la de que la
brecha sea mínima (Δ) se cumplen siempre. Lo que se sacrifica es la eficiencia global (S),
que en el criterio es secundaria. Es una degradación aceptable y además visible, porque
la salida del modelo imprime «Niveles del objetivo».

**Lección de la primera versión.** Antes del arreglo del #3, el mismo objetivo sin
truncar hacía que Gecode no compilara desde N ≈ 35 (M = 5) y, peor, que Chuffed devolviera
respuestas incorrectas sin aviso: «insatisfacible» para N = 100, M = 5, o una ubicación
con D = 818 cuando el óptimo es 514 para N = 1000. HiGHS, que trabaja en punto flotante,
también perdía precisión con N = 1000 (el objetivo superaba 2⁵³). Solo CP-SAT, con enteros
de 64 bits, era exacto. Por eso las pruebas comparan siempre contra la enumeración y no
solo contra otro solver.

## 3. Efecto del tamaño N (tabla A)

Se fijaron cinco ciudades en las mismas posiciones relativas y se escaló la cuadrícula de
N = 10 a N = 2000 (de 121 a 4 004 001 casillas).

- **La solución escala con N.** D, Δ y S crecen linealmente (D ≈ 0,74·N, Δ/D ≈ 0,27) y la
  ubicación óptima se desplaza proporcionalmente: el problema es invariante a la escala
  salvo por el redondeo a enteros. Es lo esperado, porque la distancia Manhattan es
  homogénea.
- **El tiempo del solver casi no cambia.** Gecode pasa de 0,000 a 0,011 s y CP-SAT de 0,011
  a 0,280 s. Chuffed crece más (1,9 s con N = 2000) porque su aprendizaje de cláusulas
  representa los dominios de x, y y d (de tamaño O(N)) con literales, así que el problema que aprende crece con N.
- **La enumeración sí crece como N².** Recorrer la cuadrícula en Python pasa de 0,29 s
  (N = 500) a 4,9 s (N = 2000): ≈ ×4 cada vez que N se duplica. Esto muestra la ventaja del
  modelo de restricciones: el solver poda regiones enteras de la cuadrícula en vez de
  visitarlas.
- **N sí cambia la exactitud.** Con N ≥ 500 el objetivo pierde S (sección 2).

## 4. Efecto del número de ciudades M (tabla B)

Con N = 100, cada instancia agrega ciudades dispersas a la anterior (M = 5 … 1000).

- **El tiempo crece con M, sobre todo en los solvers con aprendizaje.** El modelo tiene
  M variables d, M restricciones de exclusión y agregados `max`, `min` y `sum` de M
  términos, así que su tamaño es O(M). Gecode sigue por debajo de 0,06 s, pero Chuffed sube
  de 0,016 a 5,7 s y CP-SAT de 0,041 a 4,3 s entre M = 5 y M = 200. Con M = 500 Chuffed
  baja a 2,0 s porque el objetivo pierde S y el problema se vuelve más fácil; CP-SAT, en
  cambio, sigue subiendo (9,8 s con M = 1000).
- **D crece hacia N y la ubicación converge al centro.** D pasa de 54 a 98 km y la
  ubicación se acerca a (50, 50): con muchas ciudades repartidas, siempre hay alguna cerca
  de cada esquina y el mejor radio posible es el del centro del cuadrado.
- **Δ se acerca a D.** Δ/D pasa de 0,43 (M = 5) a 0,99 (M = 1000). Con una cuadrícula
  densa, alguna ciudad queda a 1 km del concierto, así que L = 1 y Δ = D − 1. En ese
  régimen el segundo nivel del criterio no aporta información y la decisión la toman D y
  luego S.

## 5. Efecto de la naturaleza de la entrada (tabla C)

Seis distribuciones con el mismo tamaño (N = 100, M = 49). En las seis la ubicación es la
óptima y los tres solvers coinciden.

| Distribución | Qué pasa | Δ / D |
| --- | --- | ---: |
| Agrupadas en un rincón | El concierto queda dentro del grupo, a 15 km de todas; D es mínimo pero una ciudad queda a 1 km. | 0,93 |
| Dos grupos opuestos | El concierto va cerca de la antidiagonal, casi a igual distancia de ambos grupos (D = 90). Es la distribución más equitativa. | 0,16 |
| Sobre el perímetro | El concierto queda en el centro: nadie está cerca (L = 49) y la brecha es la mitad de D. | 0,50 |
| Dispersas, colineales, malla | Hay ciudades en el interior y alguna queda a 1–4 km del concierto: Δ ≈ D. | 0,95–0,99 |

**Interpretación.** El criterio siempre minimiza el peor trayecto, pero cuánta *igualdad*
se puede lograr depende de la geometría: si alguna ciudad está cerca del centro minimax,
la brecha es inevitablemente grande. La equidad «perfecta» (Δ = 0) solo aparece en
configuraciones simétricas, como los casos 08, 09, 11 y 13 de `tests/casos/`.

El tiempo también depende de la forma: con ciudades agrupadas, el centro minimax queda
dentro de una región pequeña y los solvers terminan antes (CP-SAT 0,09 s frente a
0,6–1,2 s en las demás). Las distribuciones colineales y sobre el perímetro son las más
lentas para CP-SAT, probablemente porque muchas casillas empatan en D y la búsqueda debe separarlas por Δ y S.

## 6. Equidad y casos límite

Los casos fijos del #7 muestran cómo actúa cada nivel del criterio (todos verificados en
el #8 contra la enumeración):

- **El desempate por Δ cambia la respuesta (caso 01, enunciado N = 12).** (5, 1) y (6, 2)
  tienen D = 7; se elige (5, 1) por tener brecha 2 en lugar de 3, aunque suma 2 km más.
  Es la decisión de diseño que distingue este criterio de «minimax y luego suma».
- **Empates masivos (casos 10, 11 y 14).** Con dos ciudades en esquinas opuestas (caso 11),
  los cinco puntos de la antidiagonal empatan en (D, Δ, S); con cuatro esquinas (10) o una
  sola ciudad (14) empatan cuatro puntos. El orden de (x, y) da un resultado reproducible.
- **Mediana ocupada (casos 06 y 07).** El óptimo de la suma es una ciudad; la exclusión lo
  desplaza a un vecino y el criterio elige entre los vecinos por Δ y S.
- **Infactibilidad (caso 18).** Con la cuadrícula llena (N = 1, M = 4) los tres solvers
  responden `UNSATISFIABLE` en milisegundos; con una sola casilla libre (caso 19) la
  solución es forzada.
- **Una ciudad (casos 14–16).** Δ = 0 en todas partes; decide D (un vecino) y luego la
  posición.

## 7. Conclusiones del análisis

- La aplicación genera un modelo **correcto** en todo el rango que cabe en 32 bits y
  **aproximado pero equitativo** fuera de él: en entradas grandes conserva D y Δ óptimos y
  puede perder hasta ≈ 11 % en la suma de distancias.
- El **tamaño de la cuadrícula** casi no influye en el tiempo; el **número de ciudades** sí,
  y de forma mucho más marcada en Chuffed y CP-SAT que en Gecode. Para el uso previsto
  (decenas de ciudades) todo se resuelve en menos de un segundo, y lo que domina es la
  compilación.
- La **geometría** de la entrada decide cuánta igualdad es posible: el criterio protege
  siempre a la ciudad más lejana, pero solo logra brechas pequeñas cuando ninguna ciudad
  está cerca del centro minimax.
- **Mejora posible:** resolver en dos fases cuando el objetivo no cabe (primero D y Δ,
  luego S fijando esos valores) o recomendar CP-SAT, que admite enteros de 64 bits, para
  recuperar la exactitud en entradas grandes.
