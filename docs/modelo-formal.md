# Modelo formal para ubicar el concierto

## Conjuntos, parámetros y variables

Sea $N\in\mathbb Z_{\ge 0}$ el lado del Valle en kilómetros y sea $G=\{0,\ldots,N\}^2$ su cuadrícula, incluidos los bordes. La instancia tiene $M\in\mathbb Z_{\ge 1}$ registros de ciudades, indexados por $I=\{1,\ldots,M\}$. Cada registro contiene un nombre y una posición fija $(x_i,y_i)\in G$. El nombre identifica el registro en la salida. Cada registro tiene el mismo peso en la suma de distancias. Si se repiten coordenadas, se excluye un solo punto y cada registro aporta su propia distancia.

Las variables de decisión son $x,y\in\{0,\ldots,N\}$. La ubicación del concierto debe cumplir

$$
\forall i\in I:\quad (x,y)\ne(x_i,y_i),
$$

equivalentemente, $x\ne x_i\lor y\ne y_i$ para todo $i$. El conjunto factible base es $F=G\setminus\{(x_i,y_i):i\in I\}$. En MiniZinc, la exclusión se puede expresar como `forall(i in I)(x != cx[i] \/ y != cy[i])`, donde `cx` y `cy` contienen las coordenadas de entrada.

## Distancias y variables auxiliares

La distancia Manhattan desde la ciudad $i$ al concierto es $d_i=|x-x_i|+|y-y_i|$. Se pueden declarar auxiliares $u_i,v_i\in\{0,\ldots,N\}$ y $d_i\in\{0,\ldots,2N\}$ con las igualdades `u[i] = abs(x - cx[i])`, `v[i] = abs(y - cy[i])` y `d[i] = u[i] + v[i]`. La exclusión anterior equivale a imponer $d_i\ge 1$ para todo $i$.

Si se requieren restricciones lineales enteras explícitas, para cada diferencia $t$ (sea $x-x_i$ o $y-y_i$) y su auxiliar $w$ (sea $u_i$ o $v_i$), se introduce una variable binaria $b$ y se impone

$$
w\ge t,\qquad w\ge -t,\qquad
w\le t+2N(1-b),\qquad w\le -t+2Nb.
$$

Con $b=1$ se fija $w=t$ y con $b=0$ se fija $w=-t$. El factor $2N$ basta porque $|t|\le N$. Usar únicamente las dos cotas inferiores permite inflar distancias y alterar el mínimo y el desbalance.

Para un punto $p=(x,y)$ se definen

$$
D(p)=\max_{i\in I}d_i,\qquad L(p)=\min_{i\in I}d_i,\qquad
\Delta(p)=D(p)-L(p),\qquad S(p)=\sum_{i\in I}d_i.
$$

En MiniZinc, `max(d)`, `min(d)` y `sum(d)` expresan estas agregaciones. $D$, $L$ y $\Delta$ son enteros en $[0,2N]$ y $S$ es entero en $[0,2NM]$. Los extremos deben coincidir con los valores reales de las distancias para que las métricas sean válidas en todos los objetivos.

## Criterios para interpretar «favorecer»

Se reportan todos los puntos que optimizan el objetivo de cada criterio. Las reglas de desempate se aplican sucesivamente a esos puntos. Cuando persiste el empate, se elige el menor $x$ y luego el menor $y$ para que el resultado sea reproducible.

### Minimax

$$
\min_{p\in F}D(p).
$$

Reduce el trayecto de la ciudad que más lejos queda. Garantiza el menor radio de cobertura posible y trata cada ciudad con el mismo límite. El objetivo primario permite brechas grandes entre los trayectos y puede empatar ubicaciones con costos totales distintos. En el ejemplo de $N=12$, $(5,1)$ y $(6,2)$ tienen máximo de 7 km, con brechas de 2 y 3 km, respectivamente. Se desempata por menor $\Delta$, luego menor $S$ y finalmente por coordenadas.

### Diferencia entre máximo y mínimo

$$
\min_{p\in F}\Delta(p).
$$

Reduce la mayor diferencia de trayecto entre dos ciudades. Una brecha de cero da igualdad exacta y la medida se interpreta directamente en kilómetros. Puede igualar trayectos a costa de alejarlos a todos. Con $N=10$, $(10,5)$ es óptimo para la brecha pese a exigir hasta 13 km, mientras que $(1,7)$ logra la misma brecha con un máximo de 4 km. Se desempata por menor $D$, luego menor $S$ y finalmente por coordenadas.

### Suma con cota de desbalance

$$
\min_{p\in F,\ \Delta(p)\le B}S(p),\qquad B\in\mathbb Z_{\ge 0}.
$$

Busca el menor total de kilómetros entre las ubicaciones donde cualquier par de ciudades difiere a lo sumo en $B$ km. Hace explícita la tolerancia y permite justificarla ante el equipo. Una cota pequeña puede impedir cualquier solución aun con puntos libres, como ocurre con $B=2$ en el ejemplo de $N=10$. Una cota de $2N$ deja pasar todos los puntos libres y el objetivo vuelve a ser la suma. También puede elegir un máximo mayor que el de minimax si logra reducir el total. Se desempata por menor $D$, luego menor $\Delta$ y finalmente por coordenadas.

### Lexicográfico minimax seguido de suma

$$
\min_{p\in F}^{\mathrm{lex}}(D(p),S(p)).
$$

Primero se obtiene el máximo mínimo $D^*$. Luego se fija $D(p)=D^*$ y se minimiza $S(p)$. Así se protege el peor trayecto y se reducen los kilómetros totales dentro de ese radio. Puede preferir una brecha mayor. En el ejemplo de $N=12$ escoge $(6,2)$, que ahorra 2 km de suma frente a $(5,1)$ y aumenta la brecha en 1 km. Entre puntos con el mismo par $(D,S)$ se desempata por menor $\Delta$ y luego por coordenadas.

## Propuesta para acordar con el equipo

Proponer **minimax con desempate por desbalance y luego por suma**. La prioridad completa es minimizar lexicográficamente $(D,\Delta,S,x,y)$. La regla garantiza el menor peor trayecto y, entre los puntos que lo alcanzan, reduce la mayor diferencia entre ciudades. En $N=12$ selecciona $(5,1)$ porque mantiene el máximo de 7 km y reduce la brecha de 3 a 2 km frente a $(6,2)$, con un aumento de 2 km en la suma. La regla prescinde de una cota externa y tiene solución siempre que haya algún punto libre. Queda por acordar si el equipo prefiere esa prioridad, priorizar la suma en el primer desempate o adoptar una cota explícita de brecha.

## Mediana Manhattan y exclusión de ciudades

En la cuadrícula completa, la suma se separa en $\sum_i|x-x_i|+\sum_i|y-y_i|$. Cada término se minimiza en la mediana de su eje. Al incrementar una coordenada entera en una unidad, la suma aumenta en uno por cada dato menor o igual a la coordenada anterior y disminuye en uno por cada dato mayor. El mínimo ocurre donde esos conteos se equilibran o cambia el signo del incremento. Con $M$ impar hay una mediana por eje. Con $M$ par, cada entero entre los dos valores centrales de cada eje minimiza su término.

Con $M$ impar, las dos coordenadas medianas son valores observados. Cuando ambas corresponden a una misma ciudad, su cruce cae dentro de ella. Con $M$ par, el rectángulo de medianas también puede incluir ciudades entre los puntos que minimizan la suma. Un ejemplo del caso impar son tres ciudades alineadas horizontalmente en $(0,0)$, $(1,0)$ y $(2,0)$, para $N=2$. La única mediana bidimensional es $(1,0)$ y su suma es 2 km. Al excluir las ciudades, la suma pura se minimiza en $(1,1)$, con distancias $(2,1,2)$ y suma de 5 km. En otras distribuciones el cruce de las medianas puede quedar libre. La restricción de exclusión opera con cualquier criterio, tanto si la mediana está ocupada como si está libre.

## Casos particulares

| Caso | Comportamiento |
| --- | --- |
| Una ciudad | $D=L=S=d_1$ y $\Delta=0$ en todo punto libre. Minimax, suma con cualquier cota no negativa y el criterio lexicográfico eligen vecinos libres a distancia 1 si $N\ge1$. Para max−min todos los puntos libres empatan en el objetivo primario y el desempate por $D$ selecciona un vecino. |
| Ciudades en una línea horizontal o vertical | Fuera de la línea, todas las distancias agregan el mismo desplazamiento perpendicular respecto de la proyección, así que $\Delta$ se conserva y $D$ y $S$ crecen. Si la proyección está ocupada, el punto fuera de la línea puede ser factible y mejorar el objetivo frente a otros puntos libres. Una línea oblicua se evalúa con las distancias Manhattan de cada punto. |
| Cuadrícula totalmente ocupada | Si hay $(N+1)^2$ coordenadas ocupadas distintas, $F=\varnothing$ y todos los criterios son infactibles. |
| Empates | Se pueden informar todos los óptimos del objetivo primario. Las métricas secundarias y, en último término, el orden de coordenadas permiten reproducir una elección. |
| Ciudades en esquinas | Pueden producir conjuntos grandes de óptimos. Con ciudades en $(0,0)$ y $(N,N)$, $S=2N$ en toda la cuadrícula y el mínimo de $D$ ocurre en $x+y=N$ para $N\ge1$. Esas ubicaciones libres tienen brecha cero y el orden de coordenadas elige $(0,N)$. |
| $N=0$ | Con $M\ge1$, toda ciudad válida está en $(0,0)$ y la única ubicación se excluye. |
| $M=0$ | Se rechaza la entrada. El máximo y el mínimo de las distancias requieren al menos una ciudad. |
| Coordenadas repetidas | El número de puntos excluidos es el de posiciones distintas. Repetir un registro en una posición no altera los extremos y aumenta el peso de esa posición en la suma. |
| Cota incompatible | Con $F\ne\varnothing$, la suma con cota es factible exactamente cuando $B\ge\min_{p\in F}\Delta(p)$. |

## Resultados de la enumeración

El script [comparar_criterios.py](experimentos/comparar_criterios.py) usa $B=2$ km como valor experimental configurable con `--cota`. Las tablas incluyen todos los óptimos antes de los desempates y marcan con ✓ el punto seleccionado. Las distancias y métricas se expresan en kilómetros.

```sh
python3 docs/experimentos/comparar_criterios.py docs/experimentos/ejemplos/valle-12.txt
python3 docs/experimentos/comparar_criterios.py docs/experimentos/ejemplos/valle-10.txt
```

### Ejemplo de $N=12$

Orden de las distancias: Palmira, Cali, Buga, Tulua, RioFrio.

**Minimax**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (5, 1) | (5, 6, 7, 7, 5) | 7 | 5 | 2 | 30 | ✓ |
| (6, 2) | (5, 4, 7, 7, 5) | 7 | 4 | 3 | 28 |  |
| (7, 3) | (5, 4, 7, 7, 7) | 7 | 4 | 3 | 30 |  |

**Max−min**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (5, 0) | (6, 7, 6, 8, 6) | 8 | 6 | 2 | 33 |  |
| (5, 1) | (5, 6, 7, 7, 5) | 7 | 5 | 2 | 30 | ✓ |

**Suma con desbalance <= 2**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (5, 1) | (5, 6, 7, 7, 5) | 7 | 5 | 2 | 30 | ✓ |

**Lexicográfico minimax → suma**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (6, 2) | (5, 4, 7, 7, 5) | 7 | 4 | 3 | 28 | ✓ |

### Ejemplo de $N=10$

Orden de las distancias: La Unión, Cali, Tuluá, San Pedro.

**Minimax**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (1, 7) | (2, 4, 1, 3) | 4 | 1 | 3 | 10 | ✓ |
| (1, 8) | (1, 3, 2, 4) | 4 | 1 | 3 | 10 |  |
| (2, 6) | (4, 4, 1, 3) | 4 | 1 | 3 | 12 |  |

**Max−min**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (0, 6) | (4, 6, 3, 3) | 6 | 3 | 3 | 16 |  |
| (0, 7) | (3, 5, 2, 4) | 5 | 2 | 3 | 14 |  |
| (0, 8) | (2, 4, 3, 5) | 5 | 2 | 3 | 14 |  |
| (1, 6) | (3, 5, 2, 2) | 5 | 2 | 3 | 12 |  |
| (1, 7) | (2, 4, 1, 3) | 4 | 1 | 3 | 10 | ✓ |
| (1, 8) | (1, 3, 2, 4) | 4 | 1 | 3 | 10 |  |
| (2, 5) | (5, 5, 2, 2) | 5 | 2 | 3 | 14 |  |
| (2, 6) | (4, 4, 1, 3) | 4 | 1 | 3 | 12 |  |
| (3, 5) | (6, 4, 3, 3) | 6 | 3 | 3 | 16 |  |
| (3, 6) | (5, 3, 2, 4) | 5 | 2 | 3 | 14 |  |
| (4, 5) | (7, 5, 4, 4) | 7 | 4 | 3 | 20 |  |
| (4, 6) | (6, 4, 3, 5) | 6 | 3 | 3 | 18 |  |
| (5, 5) | (8, 6, 5, 5) | 8 | 5 | 3 | 24 |  |
| (5, 6) | (7, 5, 4, 6) | 7 | 4 | 3 | 22 |  |
| (6, 5) | (9, 7, 6, 6) | 9 | 6 | 3 | 28 |  |
| (6, 6) | (8, 6, 5, 7) | 8 | 5 | 3 | 26 |  |
| (7, 5) | (10, 8, 7, 7) | 10 | 7 | 3 | 32 |  |
| (7, 6) | (9, 7, 6, 8) | 9 | 6 | 3 | 30 |  |
| (8, 5) | (11, 9, 8, 8) | 11 | 8 | 3 | 36 |  |
| (8, 6) | (10, 8, 7, 9) | 10 | 7 | 3 | 34 |  |
| (9, 5) | (12, 10, 9, 9) | 12 | 9 | 3 | 40 |  |
| (9, 6) | (11, 9, 8, 10) | 11 | 8 | 3 | 38 |  |
| (10, 5) | (13, 11, 10, 10) | 13 | 10 | 3 | 44 |  |
| (10, 6) | (12, 10, 9, 11) | 12 | 9 | 3 | 42 |  |

**Suma con desbalance <= 2**

Infactible con esta cota.

**Lexicográfico minimax → suma**

| Punto | Distancias | Máx. | Mín. | Brecha | Suma | Selección |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| (1, 7) | (2, 4, 1, 3) | 4 | 1 | 3 | 10 | ✓ |
| (1, 8) | (1, 3, 2, 4) | 4 | 1 | 3 | 10 |  |
