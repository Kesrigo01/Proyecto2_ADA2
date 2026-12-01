# Tablas del análisis (generadas)

Generado por `docs/analisis/resumir.py` a partir de `docs/analisis/datos/`. No editar a mano. Tiempos: `solveTime` de MiniZinc (mediana de 3 corridas), sin la compilación a FlatZinc (≈ 0,1–0,2 s por corrida). La ubicación y las métricas son las de Gecode; Chuffed y CP-SAT se comparan en el texto.

## Tabla A. Serie en N (M = 5, mismas posiciones relativas)

| N | Ubicación | D | Δ | S | Niveles del objetivo | ¿Óptimo del criterio? | Gecode (s) | Chuffed (s) | CP-SAT (s) | Enumeración (s) |
| ---: | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 10 | (1, 4) | 8 | 2 | 35 | D · Δ · S · (x, y) | sí | 0,000 | 0,001 | 0,011 | 0,000 |
| 25 | (5, 11) | 18 | 4 | 79 | D · Δ · S · (x, y) | sí | 0,000 | 0,001 | 0,013 | 0,001 |
| 50 | (10, 22) | 37 | 10 | 159 | D · Δ · S | sí | 0,001 | 0,004 | 0,020 | 0,003 |
| 100 | (21, 45) | 74 | 19 | 317 | D · Δ · S | sí | 0,001 | 0,010 | 0,035 | 0,011 |
| 250 | (53, 112) | 185 | 50 | 787 | D · Δ · S | sí | 0,001 | 0,047 | 0,042 | 0,076 |
| 500 | (57, 175) | 370 | 100 | 1675 | D · Δ | no (óptimo: (107, 225), S=1575) | 0,002 | 0,109 | 0,090 | 0,289 |
| 1000 | (115, 350) | 739 | 199 | 3349 | D · Δ | no (óptimo: (214, 449), S=3151) | 0,005 | 0,378 | 0,103 | 1,276 |
| 2000 | (231, 701) | 1477 | 399 | 6692 | D · Δ | no (óptimo: (430, 900), S=6294) | 0,011 | 1,882 | 0,280 | 4,911 |

## Tabla B. Serie en M (N = 100, cada instancia extiende la anterior)

| M | Ubicación | D | Δ | S | Niveles del objetivo | ¿Óptimo del criterio? | Gecode (s) | Chuffed (s) | CP-SAT (s) | Enumeración (s) |
| ---: | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 5 | (54, 47) | 54 | 23 | 233 | D · Δ · S | sí | 0,001 | 0,016 | 0,041 | 0,011 |
| 10 | (38, 49) | 72 | 60 | 451 | D · Δ · S | sí | 0,001 | 0,028 | 0,064 | 0,016 |
| 20 | (46, 53) | 82 | 78 | 1093 | D · Δ · S | sí | 0,003 | 0,134 | 0,154 | 0,028 |
| 50 | (48, 56) | 87 | 83 | 2497 | D · Δ · S | sí | 0,007 | 0,685 | 0,834 | 0,066 |
| 100 | (48, 56) | 87 | 83 | 4925 | D · Δ · S | sí | 0,013 | 1,992 | 1,552 | 0,117 |
| 200 | (43, 55) | 93 | 84 | 10180 | D · Δ · S | sí | 0,024 | 5,735 | 4,284 | 0,281 |
| 500 | (49, 52) | 95 | 93 | 25140 | D · Δ | no (óptimo: (50, 51), S=25110) | 0,048 | 2,031 | 7,962 | 0,600 |
| 1000 | (47, 51) | 98 | 97 | 49866 | D · Δ | no (óptimo: (48, 50), S=49786) | 0,057 | 3,765 | 9,831 | 1,036 |

## Tabla C. Naturaleza de la entrada (N = 100, M = 49)

| Distribución | Ubicación | D | Δ | S | Δ / D | ¿Óptimo? | Gecode (s) | Chuffed (s) | CP-SAT (s) |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| dispersas | (48, 56) | 87 | 83 | 2438 | 0,95 | sí | 0,007 | 0,607 | 0,879 |
| agrupadas en un rincón | (9, 8) | 15 | 14 | 324 | 0,93 | sí | 0,001 | 0,035 | 0,091 |
| dos grupos opuestos | (12, 90) | 90 | 14 | 4057 | 0,16 | sí | 0,006 | 0,394 | 0,495 |
| colineales | (49, 50) | 51 | 50 | 1251 | 0,98 | sí | 0,004 | 0,725 | 1,031 |
| sobre el perímetro | (49, 49) | 98 | 49 | 3674 | 0,50 | sí | 0,006 | 0,720 | 1,238 |
| malla regular | (49, 50) | 101 | 100 | 2807 | 0,99 | sí | 0,003 | 0,542 | 0,637 |

## Tabla D. Exactitud del objetivo truncado a 32 bits (Gecode)

| N | M | Niveles del objetivo | Instancias | D y Δ óptimos | Ubicación exacta | S mínima | Exceso máx. de S (km) | Exceso máx. relativo | Exceso medio cuando hay (km) |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 40 | 3 | D · Δ · S | 25 | 25/25 | 25/25 | 25/25 | 0 | 0,0 % | — |
| 60 | 10 | D · Δ · S | 25 | 25/25 | 25/25 | 25/25 | 0 | 0,0 % | — |
| 100 | 30 | D · Δ · S | 25 | 25/25 | 25/25 | 25/25 | 0 | 0,0 % | — |
| 500 | 5 | D · Δ | 25 | 25/25 | 18/25 | 18/25 | 178 | 11,5 % | 56,0 |
| 300 | 20 | D · Δ | 25 | 25/25 | 19/25 | 19/25 | 228 | 10,9 % | 63,7 |
| 200 | 50 | D · Δ | 25 | 25/25 | 21/25 | 21/25 | 220 | 3,6 % | 71,0 |
