# ¿Dónde pongo mi concierto?

**Ubicación equitativa en una cuadrícula con distancia Manhattan mediante MiniZinc**

Segundo proyecto de *Análisis y Diseño de Algoritmos II*, Universidad del Valle, 2026-2.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![MiniZinc](https://img.shields.io/badge/MiniZinc-2.11-1F4E79)
![Dependencias](https://img.shields.io/badge/dependencias-solo%20biblioteca%20est%C3%A1ndar-2E7D32)
![Pruebas](https://img.shields.io/badge/pruebas-40%20unittest-2E7D32)

Es una aplicación de escritorio que lee una instancia del problema, la valida y **genera el código MiniZinc** del modelo de optimización. El código queda listo para copiarlo y ejecutarlo en el IDE de MiniZinc. Como exige el enunciado, la aplicación **no resuelve** el problema: la ubicación la calcula el solucionador. Los detalles del modelo, la implementación, las pruebas y el análisis están en el informe [`informe/main.pdf`](informe/main.pdf).

## Contenido

1. [Problema](#problema)
2. [Modelo matemático](#modelo-matemático)
3. [Codificación en MiniZinc](#codificación-en-minizinc)
4. [Requisitos](#requisitos)
5. [Uso](#uso)
6. [Estructura del repositorio](#estructura-del-repositorio)
7. [Pruebas](#pruebas)
8. [Resultados principales](#resultados-principales)
9. [Reproducir los experimentos](#reproducir-los-experimentos)
10. [Limitaciones](#limitaciones)
11. [Autores](#autores)

## Problema

El Valle del Cauca se representa como un cuadrado de $N \times N$ km, con la esquina inferior izquierda en $(0,0)$. Hay $M$ ciudades, cada una en una intersección entera de la cuadrícula. Se busca una intersección para el concierto que cumpla dos condiciones:

1. **No coincide con ninguna ciudad.**
2. **No favorece a unas ciudades sobre otras.** Las distancias deben ser relativamente equitativas.

La distancia es la de Manhattan, $d\big((a,b),(c,d)\big) = |a-c| + |b-d|$.

## Modelo matemático

### Conjuntos y parámetros

| Símbolo | Significado |
| --- | --- |
| $N \in \mathbb{Z}_{\ge 1}$ | Lado del Valle, en km |
| $G = \lbrace 0,\dots,N \rbrace^2$ | Intersecciones de la cuadrícula, bordes incluidos |
| $I = \lbrace 1,\dots,M \rbrace$ | Índices de las ciudades, con $M \ge 1$ |
| $(x_i, y_i) \in G$ | Posición de la ciudad $i$ |

### Variables de decisión

$$
x,\; y \in \lbrace 0,\dots,N \rbrace .
$$

### Restricción de exclusión

$$
(x,y) \neq (x_i,y_i) \qquad \forall\, i \in I .
$$

Por tanto, el conjunto factible es $F = G \setminus \lbrace (x_i,y_i) : i \in I \rbrace$. Si las $(N+1)^2$ intersecciones están ocupadas, $F = \varnothing$ y la instancia es infactible.

### Métricas de una ubicación

Para $p = (x,y)$, con $d_i = |x-x_i| + |y-y_i|$:

$$
D(p) = \max_{i \in I} d_i, \qquad
L(p) = \min_{i \in I} d_i, \qquad
\Delta(p) = D(p) - L(p), \qquad
S(p) = \sum_{i \in I} d_i .
$$

- $D$: distancia de la ciudad más alejada.
- $\Delta$: brecha entre la ciudad más alejada y la más cercana.
- $S$: kilómetros totales recorridos.

### Criterio de equidad

Se compararon cuatro formalizaciones de «no favorecer»:

| Criterio | Problema | Defecto observado |
| --- | --- | --- |
| Minimax | $\min D$ | No controla la brecha entre ciudades |
| Diferencia máx.–mín. | $\min \Delta$ | Puede igualar alejando a todas las ciudades |
| Suma con cota | $\min S$ s.a. $\Delta \le B$ | Depende de un parámetro $B$ y puede ser infactible |
| Lexicográfico minimax–suma | $\min^{\text{lex}} (D, S)$ | Acepta brechas evitables |

El modelo adopta la minimización **lexicográfica** de

$$
\boxed{\;\big(D,\; \Delta,\; S,\; x,\; y\big)\;}
$$

- $D$ va primero porque garantiza que ninguna ciudad quede más lejos de lo necesario.
- $\Delta$ elimina el favoritismo entre las ubicaciones con el mismo radio.
- $S$ reduce el recorrido total entre las que siguen empatadas.
- $(x,y)$ hace el resultado reproducible.

El criterio no necesita parámetros externos y tiene solución siempre que $F \neq \varnothing$.

> **Ejemplo del enunciado ($N = 12$).** Los puntos $(5,1)$ y $(6,2)$ empatan en $D = 7$.
> - $(5,1)$ tiene $\Delta = 2$ y $S = 30$.
> - $(6,2)$ tiene $\Delta = 3$ y $S = 28$.
>
> El criterio elige $(5,1)$: acepta 2 km más de recorrido total a cambio de 1 km menos de brecha.

## Codificación en MiniZinc

MiniZinc minimiza **una sola** expresión entera, así que el orden lexicográfico se codifica con pesos. Sean:

$$
R = 2N + 1, \qquad R_S = 2NM + 1, \qquad R_P = (N+1)^2 ,
$$

los rangos de $D$ y $\Delta$, de $S$ y de la posición, respectivamente. El objetivo es

$$
Z = \Big( \big( D\,R + \Delta \big)\, R_S + S \Big)\, R_P + \big( x\,(N+1) + y \big).
$$

**Corrección.** Cada término inferior está acotado por el rango de su nivel:

- $0 \le \Delta < R$
- $0 \le S < R_S$
- $0 \le x(N+1)+y < R_P$

Entonces una mejora de una unidad en un nivel compensa cualquier empeoramiento de todos los niveles inferiores. Por tanto, minimizar $Z$ equivale a minimizar la tupla en orden lexicográfico.

### Límite de 32 bits

Gecode y Chuffed representan los enteros con 32 bits, y $Z_{\max} \approx R^2 R_S R_P$ supera $2^{31}$ muy pronto. Por ejemplo, con $N = 100$ y $M = 5$ ya es del orden de $10^{11}$.

El modelo ([`minizinc/concierto.mzn`](minizinc/concierto.mzn)) incluye los niveles **por prioridad mientras quepan** bajo $\Lambda = 2\,147\,000\,000$:

$$
\text{incluir } S \iff R^2 \le \left\lfloor \tfrac{\Lambda}{R_S} \right\rfloor,
\qquad
\text{incluir } (x,y) \iff \text{incluir } S \;\wedge\; R^2 R_S \le \left\lfloor \tfrac{\Lambda}{R_P} \right\rfloor .
$$

$D$ y $\Delta$ se incluyen siempre. Como $R^2 R_S \approx 8N^3M$, el nivel $S$ se pierde aproximadamente cuando

$$
N^3 M \gtrsim \frac{\Lambda}{8} \approx 2.7 \times 10^{8}.
$$

Si se omite la posición, la anotación `int_search([x, y], input_order, indomain_min)` hace que la búsqueda tome, entre los óptimos, el de menor $x$ y luego menor $y$. La salida del modelo informa qué niveles se usaron.

### Tamaño del modelo

El modelo tiene $2 + M$ variables principales ($x$, $y$ y una distancia por ciudad) y $O(M)$ restricciones, y no depende del número de casillas $(N+1)^2$. Como referencia independiente, la enumeración exhaustiva cuesta $\Theta(N^2 M)$.

## Requisitos

| Componente | Versión | Uso |
| --- | --- | --- |
| Python | 3.10 o superior, con Tkinter | Aplicación y pruebas |
| MiniZinc | 2.11 (incluye Gecode, Chuffed y OR-Tools CP-SAT) | Ejecutar el código generado |

La aplicación usa solo la biblioteca estándar y no requiere `pip install`. En algunas distribuciones de Linux, Tkinter se instala aparte (`python3-tk` o `tk`).

## Uso

### Interfaz gráfica

Desde la raíz del repositorio:

```bash
python3 -m app
```

1. Escriba la entrada, ábrala desde un archivo (**Abrir archivo…**, `Ctrl+O`) o use **Cargar ejemplo**.
2. Revise la tabla con $N$, $M$ y las ciudades tal como se interpretaron.
3. Pulse **Solucionar problema** (`Ctrl+Enter` o `F5`).
   - Si la entrada es válida, aparece el código MiniZinc, que se copia con **Copiar**.
   - Si no lo es, se muestran **todos** los errores con su número de línea.
4. Pegue el código en el IDE de MiniZinc y ejecútelo.

### Formato de entrada

```text
12
5
Palmira 2 3
Cali 10 2
Buga 11 0
Tulua 0 3
RioFrio 1 2
```

La primera línea es $N$ y la segunda $M$. Siguen $M$ líneas con el formato `nombre X Y`. Los dos últimos campos son las coordenadas y el resto es el nombre, así que se admiten nombres compuestos como `La Unión 1 9`.

El parser valida lo siguiente:

- $N, M \in \mathbb{Z}_{\ge 1}$.
- Hay exactamente $M$ líneas de ciudades.
- Las coordenadas son enteras y están en $[0, N]$.
- No hay nombres repetidos, sin distinguir mayúsculas.
- No hay dos ciudades en la misma posición.

### Ejecutar el modelo desde la terminal

El modelo también se puede ejecutar directamente con los archivos de datos incluidos:

```bash
minizinc --solver gecode minizinc/concierto.mzn minizinc/datos/valle-12.dzn
```

```text
Ubicación: (5, 1)
Distancia máxima: 7
Desbalance (max-min): 2
Suma de distancias: 30
Niveles del objetivo: D, desbalance, suma, posición
Distancias:
  Palmira: 5
  Cali: 6
  Buga: 7
  Tulua: 7
  RioFrio: 5
```

Con `minizinc/datos/infactible.dzn` (cuadrícula llena), el resultado es `=====UNSATISFIABLE=====`.

## Estructura del repositorio

```text
.
├── app/                        Aplicación
│   ├── __main__.py             Punto de entrada: conecta parser, generador e interfaz
│   ├── parser.py               Lectura y validación de la entrada
│   ├── generador.py            Datos de la instancia + modelo → código MiniZinc
│   └── gui.py                  Interfaz Tkinter
├── minizinc/
│   ├── concierto.mzn           Modelo de optimización
│   └── datos/                  Instancias .dzn de ejemplo
├── tests/
│   ├── test_parser.py          Pruebas unitarias del parser
│   ├── test_gui.py             Pruebas de la interfaz con dobles de prueba
│   ├── ejecutar_pruebas.py     Ejecuta los casos fijos en MiniZinc
│   └── casos/                  24 casos fijos, valores esperados y generador
├── docs/
│   ├── modelo-formal.md        Modelo formal y comparación de criterios
│   ├── casos_limite.md         Casos particulares justificados
│   ├── resultados_pruebas*.md  Resultados por solucionador
│   ├── analisis/               Experimentos, datos CSV, tablas y análisis
│   ├── experimentos/           Comparación de criterios por enumeración
│   └── sustentacion/           Guías de estudio
└── informe/                    Informe en LaTeX y PDF final
```

La dependencia entre módulos va en un solo sentido: `gui` → `parser`, `generador`. La interfaz recibe el parser y el generador como parámetros, así que se puede probar con versiones simuladas.

## Pruebas

**Pruebas unitarias** (parser e interfaz, 40 pruebas):

```bash
python3 -m unittest
```

Las pruebas de la interfaz se omiten automáticamente si no hay un entorno gráfico disponible.

**Pruebas de extremo a extremo.** Cada uno de los 24 casos de [`tests/casos/`](tests/casos/README.md) sigue el mismo camino que un usuario: parser, generador y MiniZinc. El resultado se compara con una enumeración exhaustiva de la cuadrícula, independiente del modelo:

```bash
python3 tests/ejecutar_pruebas.py --solver gecode     # también: chuffed, cp-sat (predeterminado)
```

El resultado se escribe en `docs/resultados_pruebas_<solver>.md`. Si `minizinc` no está en el `PATH`, use `--minizinc RUTA`.

Los casos cubren:

- los dos ejemplos del enunciado;
- ciudades dispersas, agrupadas, colineales, simétricas y en esquinas;
- empates múltiples;
- una sola ciudad;
- una cuadrícula llena (infactible) y una con una única casilla libre;
- dos series de escala, con $N$ hasta $1000$ y $M$ hasta $500$.

## Resultados principales

Los resultados se midieron con MiniZinc 2.11.0, con Gecode 6.6.0, Chuffed 0.14.0 y OR-Tools CP-SAT 9.15. El análisis completo está en [`docs/analisis/analisis.md`](docs/analisis/analisis.md) y en el informe.

- **Corrección.** Los tres solucionadores obtienen la ubicación de la enumeración en los **24 casos fijos** y en todas las instancias de las series de $N$, $M$ y distribución.
- **Exactitud con el objetivo truncado.** Se probaron 25 instancias aleatorias por tamaño con Gecode:

| $N$ | $M$ | Niveles | $D, \Delta$ óptimos | Ubicación exacta | Exceso máx. de $S$ |
| ---: | ---: | --- | :---: | :---: | ---: |
| 40 | 3 | $D, \Delta, S$ | 25/25 | 25/25 | 0 % |
| 60 | 10 | $D, \Delta, S$ | 25/25 | 25/25 | 0 % |
| 100 | 30 | $D, \Delta, S$ | 25/25 | 25/25 | 0 % |
| 500 | 5 | $D, \Delta$ | 25/25 | 18/25 | 11.5 % |
| 300 | 20 | $D, \Delta$ | 25/25 | 19/25 | 10.9 % |
| 200 | 50 | $D, \Delta$ | 25/25 | 21/25 | 3.6 % |

  Cuando se omite $S$, las dos garantías de equidad ($D$ y $\Delta$) se conservan siempre. Lo que se pierde es la eficiencia global.
- **Tiempo según $N$.** Con $M = 5$, Gecode pasa de 0.3 ms a 11 ms cuando la cuadrícula crece de $11^2$ a $2001^2 \approx 4 \times 10^6$ casillas. La enumeración crece como $\Theta(N^2)$ y llega a 4.9 s.
- **Tiempo según $M$.** Con $N = 100$, entre $M = 5$ y $M = 200$:
  - Chuffed pasa de 0.016 s a 5.7 s.
  - CP-SAT pasa de 0.041 s a 4.3 s.
  - Gecode no supera 0.06 s.

  El costo lo fija el número de ciudades, no el área.
- **Distribución de las ciudades.** La razón $\Delta / D$ depende de la geometría:
  - 0.16 con dos grupos opuestos;
  - 0.50 sobre el perímetro;
  - 0.95 o más cuando hay ciudades en el interior.

  La igualdad exacta, $\Delta = 0$, solo aparece en configuraciones simétricas.

## Reproducir los experimentos

```bash
python3 docs/analisis/experimentos.py [--minizinc RUTA] [serie_n serie_m naturaleza exactitud]
python3 docs/analisis/resumir.py
```

1. El primer comando genera las instancias con semilla fija, las ejecuta con los tres solucionadores y escribe los CSV en `docs/analisis/datos/`.
2. El segundo construye [`docs/analisis/tablas.md`](docs/analisis/tablas.md) a partir de esos CSV.

Los tiempos son el `solveTime` de MiniZinc, como mediana de tres ejecuciones, sin incluir la compilación a FlatZinc.

Para recompilar el informe:

```bash
cd informe && tectonic main.tex     # o: latexmk -pdf main.tex
```

## Limitaciones

- **Enteros de 32 bits.** Cuando $N^3 M \gtrsim 2.7 \times 10^8$, el objetivo omite $S$ y la ubicación puede no ser la del criterio completo. Una solución en dos etapas (primero $D$, luego $\Delta$ y $S$) evitaría el problema.
- **Todas las ciudades pesan igual.** El modelo no considera la población ni que el desplazamiento real no sigue la cuadrícula.
- **El desempate no es neutral.** Entre óptimos equivalentes, el orden por $(x,y)$ favorece la esquina inferior izquierda.
- **La aplicación no ejecuta el modelo.** Por diseño, no comprueba el resultado del solucionador.

## Autores

| Nombre | Código |
| --- | --- |
| Pablo Nicolás Marín González | 2459440 |
| Kevin Steven Rico González | 2411024 |

Proyecto académico para el curso *Análisis y Diseño de Algoritmos II*, Universidad del Valle, 2026-2.
