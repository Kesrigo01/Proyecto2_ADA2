# Guía de sustentación — Pablo (issue #14)

Material de estudio para la sustentación individual. Cubre lo que el issue pide dominar:
el modelo formal y el criterio de «favorecer», el parser y la GUI, y el análisis de
pruebas. Cada bloque termina con preguntas probables y una respuesta corta.

Fuentes en el repositorio: `docs/modelo-formal.md` (#1), `docs/casos_limite.md` (#2),
`minizinc/concierto.mzn` (#3), `app/parser.py` (#4), `app/generador.py` (#5),
`app/gui.py` (#6), `tests/casos/` (#7), `docs/resultados_pruebas.md` (#8) y
`docs/analisis/analisis.md` (#9).

---

## 1. El problema en una frase

Dado un cuadrado de N × N km con M ciudades en coordenadas enteras, elegir una
intersección entera (x, y) que **no coincida con ninguna ciudad** y que **no favorezca a
unas ciudades sobre otras**, midiendo con distancia Manhattan `|x − xᵢ| + |y − yᵢ|`.
La aplicación **no resuelve**: valida la entrada y genera el código MiniZinc.

## 2. Modelo formal

- **Parámetros:** N, M, nombre[i], cx[i], cy[i].
- **Variables:** x, y ∈ {0..N}. Auxiliares: d[i] ∈ {0..2N}.
- **Restricciones:**
  - Exclusión: `forall(i)(x != cx[i] \/ y != cy[i])`, equivalente a `d[i] ≥ 1`.
  - Distancias: `d[i] = abs(x − cx[i]) + abs(y − cy[i])`.
- **Métricas:** D = máx dᵢ (peor trayecto), L = mín dᵢ, Δ = D − L (brecha), S = Σ dᵢ (total).
- **Factible** si queda alguna casilla libre: M < (N+1)² con posiciones distintas.

### Criterio adoptado: minimizar lexicográficamente (D, Δ, S, x, y)

1. **D primero:** ninguna ciudad queda más lejos de lo necesario (garantía fácil de explicar).
2. **Δ después:** entre los que empatan en D, reduce la diferencia entre la ciudad más
   favorecida y la menos favorecida. Esto es lo que ataca el «favoritismo».
3. **S:** entre los que empatan en D y Δ, menos kilómetros totales.
4. **x, y:** desempate determinista para que el resultado sea reproducible.

**Ejemplo clave (N = 12):** (5,1) y (6,2) tienen D = 7. (5,1) tiene Δ = 2, S = 30;
(6,2) tiene Δ = 3, S = 28. Se elige **(5,1)**: se aceptan 2 km más de total para
reducir 1 km la brecha. Es la decisión más discutible; se justifica porque el enunciado
pide no favorecer antes que minimizar el total.

### Por qué se descartaron los otros criterios

| Criterio | Problema |
| --- | --- |
| Solo suma (mediana) | Ignora la equidad. Con dos ciudades en esquinas opuestas, 23 puntos empatan, incluso pegados a una ciudad. Además la mediana suele caer **sobre** una ciudad. |
| Solo Δ (máx − mín) | Puede igualar alejando a todos: con N = 10, (10,5) tiene la misma brecha que (1,7) pero 13 km de máximo frente a 4. Con una sola ciudad no distingue nada (Δ = 0 en todas partes). |
| Suma con cota Δ ≤ B | Requiere elegir B a mano y puede ser infactible aunque haya casillas libres (B = 2 en el ejemplo N = 10). |
| Minimax → suma | Puede preferir una brecha mayor: elige (6,2) en el ejemplo N = 12. |

### Codificación en MiniZinc (lo que hay que saber explicar)

MiniZinc minimiza **una** expresión, así que el orden lexicográfico se codifica con pesos:

    Z = ((D·R + Δ)·K_S + S)·K_P + (x·(N+1) + y),   R = 2N+1, K_S = 2NM+1, K_P = (N+1)²

Cada nivel se multiplica por el rango completo de los niveles inferiores, así que mejorar
un nivel superior siempre compensa cualquier empeoramiento de los inferiores.

**Límite de 32 bits.** Gecode (solver por defecto del IDE) y Chuffed usan enteros de
32 bits (≈ 2,1·10⁹). Z crece como ~16·N⁵·M: con N = 100 y M = 5 ya es ≈ 4·10¹¹. Con la
primera versión del modelo, Gecode no compilaba desde N ≈ 35 (M = 5) y Chuffed daba
respuestas **incorrectas** sin avisar (por ejemplo, «insatisfacible» con N = 100). El
modelo actual incluye los niveles por prioridad mientras quepan (D y Δ siempre; luego S;
luego la posición) y deja el resto a una búsqueda `int_search([x, y], input_order,
indomain_min)`. La salida informa los niveles usados en «Niveles del objetivo». El
efecto sobre la exactitud está medido en el análisis (sección 5).

### Preguntas probables

- **¿Por qué Manhattan y no euclidiana?** Lo fija el enunciado: se viaja por una
  cuadrícula de calles. Además mantiene todo entero, que es lo que manejan bien los
  solvers de restricciones.
- **¿Por qué no basta minimizar la suma?** Porque la suma no mira la distribución:
  puede dejar a una ciudad lejísimos si las demás quedan cerca. Además su mínimo (la
  mediana por ejes) a menudo es una ciudad, que está prohibida.
- **¿Por qué D antes que Δ y no al revés?** Si Δ va primero, se pueden igualar las
  distancias alejando a todas (ejemplo N = 10). D primero garantiza el menor radio.
- **¿Siempre hay solución?** Sí, mientras quede una casilla libre. Si las (N+1)² están
  ocupadas, MiniZinc responde `UNSATISFIABLE` (caso 18).
- **¿Qué pasa si hay empate total?** Decide el menor x y luego el menor y.
- **¿Por qué hacen falta los pesos?** MiniZinc no tiene objetivo lexicográfico estándar
  (la anotación experimental `goal_hierarchy` no la respetan los solvers del paquete).
- **¿Qué cambia si D y Δ empatan pero S no cabe en 32 bits?** El modelo ya no garantiza
  el mínimo de S; la búsqueda toma el menor x, y entre los óptimos de (D, Δ). Ver el
  análisis para cuánto se pierde.

## 3. Parser (app/parser.py)

- Entrada: línea 1 = N, línea 2 = M, luego M líneas `nombre x y`.
- El **nombre puede tener espacios**: las dos últimas palabras son x e y; el resto es el
  nombre (`La Unión 1 9`).
- Devuelve `Instancia(n, ciudades)` (dataclasses inmutables) o lanza `ErrorEntrada` con
  **todos** los errores, cada uno con su número de línea, no solo el primero.
- Valida: N y M enteros ≥ 1; exactamente M líneas de ciudades; cada línea con nombre y
  dos enteros; coordenadas en [0, N]; nombres no repetidos (sin distinguir mayúsculas);
  posiciones no repetidas.

### Preguntas probables

- **¿Por qué reportar todos los errores?** El usuario corrige todo de una vez en lugar
  de ir error por error.
- **¿Por qué rechazar posiciones repetidas?** Una ciudad repetida pesaría doble en la
  suma sin que el usuario lo note. Se prefirió un error claro (recomendación del #2).
- **¿Por qué N ≥ 1?** Con N = 0 hay una sola casilla y cualquier ciudad la ocupa: siempre
  sería infactible.
- **¿Cómo se prueba?** `tests/test_parser.py`, 32 pruebas con unittest.

## 4. Interfaz gráfica (app/gui.py)

- Tkinter + ttk, sin dependencias externas. `python3 -m app` la abre.
- **Inyección de dependencias:** `AppConcierto(root, parsear, generar)` recibe las
  funciones; por eso se prueba con dobles sin depender del parser ni del generador reales.
  `app/__main__.py` conecta las reales (y adapta la `Instancia` a la firma
  `generar_minizinc(n, ciudades)` del generador).
- Componentes: área de entrada (con ejemplo N = 12 precargado y «Abrir archivo…»),
  vista de la entrada interpretada (N, M y tabla Ciudad | X | Y, que se actualiza al
  escribir con un retardo de 400 ms), panel de errores (no ventana modal), botón
  «Solucionar problema» (Ctrl+Enter / F5) y salida MiniZinc de solo lectura pero
  seleccionable, con botón «Copiar» y aviso en la barra de estado.
- **No** muestra la solución ni un plano cartesiano: lo prohíbe el enunciado («no se
  aceptan soluciones que den el resultado dentro de la aplicación»).
- Pruebas: `tests/test_gui.py`, 8 pruebas (flujo válido, errores, copiar, solo lectura…).

### Preguntas probables

- **¿Por qué la salida es de solo lectura?** Para que lo que se pega en MiniZinc sea
  exactamente lo generado; se puede seleccionar y copiar, no editar.
- **¿Qué pasa si cambio la entrada después de generar?** El código anterior se conserva y
  la barra de estado avisa que hay que volver a pulsar «Solucionar».
- **¿Por qué inyección de dependencias?** Desacopla la interfaz: el parser y el generador
  se escribieron en paralelo y la GUI se pudo probar antes de que existieran.

## 5. Análisis de pruebas (resumen para la sustentación)

Detalle completo, tablas y cifras en `docs/analisis/analisis.md` (#9).

**Cómo se probó.** Todo pasa por el mismo camino que la app (parser → generador →
MiniZinc) y se compara con una **enumeración exhaustiva en Python**, independiente del
modelo. Solvers: Gecode (por defecto del IDE), Chuffed y CP-SAT. 24 casos fijos (#7/#8) +
4 experimentos: serie en N, serie en M, seis distribuciones y 150 instancias aleatorias
para medir la exactitud con 32 bits.

**Cinco cifras para recordar**

| Hecho | Cifra |
| --- | --- |
| Casos fijos correctos | 24/24 con los tres solvers |
| Instancias donde el objetivo pierde S | D y Δ óptimos 75/75; ubicación exacta 58/75 (77 %); S hasta +11,5 % |
| Efecto de N (10 → 2000, M = 5) | Gecode 0,3 ms → 11 ms; la enumeración crece como N² (4,9 s) |
| Efecto de M (5 → 200, N = 100) | Chuffed 0,016 → 5,7 s; CP-SAT 0,041 → 4,3 s; Gecode < 0,06 s |
| Δ/D según distribución (N = 100, M = 49) | dos grupos 0,16 · perímetro 0,50 · ciudades en el interior ≈ 0,95 |

**Ideas que hay que saber explicar**

1. **N casi no cuesta, M sí.** El solver no recorre las (N+1)² casillas: la propagación
   de `abs` y `max` acota x e y. En cambio, cada ciudad agrega una variable d, una
   restricción de exclusión y términos en `max`, `min` y `sum`: el modelo es O(M).
2. **La solución escala con N.** Con las mismas posiciones relativas, D, Δ y S crecen
   linealmente y la ubicación se mueve en proporción (D ≈ 0,74 N): la distancia Manhattan
   es homogénea.
3. **Con muchas ciudades, Δ ≈ D.** Siempre hay una ciudad a 1 km del concierto, así que
   L = 1 y el desempate por brecha deja de discriminar; el criterio actúa como
   minimax → suma. La ubicación converge al centro del cuadrado.
4. **La geometría decide cuánta igualdad es posible.** El criterio siempre protege a la
   ciudad más lejana, pero la brecha solo es pequeña si ninguna ciudad está cerca del
   centro minimax (dos grupos opuestos, perímetro). Δ = 0 solo en casos simétricos
   (08, 09, 11, 13).
5. **El truncamiento a 32 bits respeta la equidad.** Si N³·M ≳ 2,7·10⁸ se omite S: D y Δ
   siguen siendo óptimos y solo se pierde eficiencia (total de km). Omitir solo la
   posición no cuesta nada: la búsqueda `indomain_min` encuentra primero el menor (x, y).
6. **Por qué comparar con una referencia independiente.** Con la primera versión del
   objetivo, Chuffed respondía «insatisfacible» con N = 100 y una ubicación con D = 818
   (óptimo 514) con N = 1000, sin ningún error. Comparar solo contra otro solver no lo
   habría detectado.

**Preguntas probables**

- **¿Qué pasa si N es muy grande?** El tiempo apenas cambia; lo que cambia es que el
  objetivo deja de caber en 32 bits y se pierde la garantía sobre S (no sobre D ni Δ).
- **¿Y si hay muchas ciudades?** El tiempo crece, sobre todo en Chuffed y CP-SAT; con
  decenas de ciudades sigue por debajo de 1 s y domina la compilación (≈ 0,15 s).
- **¿Cómo se sabe que el resultado es correcto?** Por la enumeración de toda la
  cuadrícula, que no usa el modelo, más la verificación a mano de los casos 06, 09, 11,
  12 y 19.
- **¿Cómo se arreglaría la pérdida de exactitud?** Resolver en dos fases (primero D y Δ,
  luego S con esos valores fijos) o usar CP-SAT con enteros de 64 bits.
- **¿Por qué tarda menos con ciudades agrupadas?** La región donde puede estar el óptimo
  es pequeña (CP-SAT 0,09 s frente a 0,5–1,2 s).

## 6. Simulacro con Kevin

Criterio de aceptación del #14: hacer el simulacro de preguntas con Kevin. Sugerencia de
dinámica (20–30 min): Kevin elige 8–10 preguntas de las secciones 2 a 5 sin avisar el
orden; responder en menos de un minuto cada una y, para dos de ellas, demostrar en vivo
(abrir la app, cargar un caso de `tests/casos/`, generar el código y ejecutarlo en el IDE
de MiniZinc con Gecode). Anotar aquí las preguntas que costaron:

- [ ] Simulacro realizado (fecha: ______)
- Preguntas difíciles:
  -
