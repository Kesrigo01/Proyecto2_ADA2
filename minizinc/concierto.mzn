% Ubicación del concierto en el Valle (issue #3).
% Modelo formal: docs/modelo-formal.md
%
% Criterio: minimizar lexicográficamente (D, Δ, S, x, y), donde
%   D = distancia máxima, Δ = D - min(d), S = suma de distancias.
% Si no queda ninguna intersección libre el modelo es infactible.

int: N;                              % lado del Valle: x, y en [0, N]
int: M;                              % número de ciudades
set of int: CIUDADES = 1..M;
array[CIUDADES] of string: nombre;
array[CIUDADES] of int: cx;
array[CIUDADES] of int: cy;

constraint assert(N >= 0, "N debe ser >= 0");
constraint assert(M >= 1, "M debe ser >= 1");
constraint assert(forall(i in CIUDADES)(cx[i] in 0..N /\ cy[i] in 0..N),
                  "Hay coordenadas de ciudades fuera de [0, N]");

var 0..N: x;
var 0..N: y;

% No se puede caer sobre una ciudad.
constraint forall(i in CIUDADES)(x != cx[i] \/ y != cy[i]);

% Distancias Manhattan.
array[CIUDADES] of var 0..2*N: d;
constraint forall(i in CIUDADES)(d[i] = abs(x - cx[i]) + abs(y - cy[i]));

var 0..2*N: dmax = max(d);
var 0..2*N: dmin = min(d);
var 0..2*N: desbalance = dmax - dmin;
var 0..2*N*M: suma = sum(d);

% Objetivo lexicográfico codificado con pesos.
% Cada nivel pesa más que el máximo del nivel inferior.
int: P_POS  = (N + 1) * (N + 1);     % x*(N+1)+y < P_POS
int: P_SUMA = P_POS;                 % suma <= 2*N*M
int: P_DESB = P_SUMA * (2 * N * M + 1);
int: P_MAX  = P_DESB * (2 * N + 1);

var int: objetivo = dmax * P_MAX + desbalance * P_DESB
                    + suma * P_SUMA + (x * (N + 1) + y);

solve minimize objetivo;

output [
  "Ubicación: (\(x), \(y))\n",
  "Distancia máxima: \(dmax)\n",
  "Desbalance (max-min): \(desbalance)\n",
  "Suma de distancias: \(suma)\n",
  "Distancias:\n"
] ++ [
  "  " ++ nombre[i] ++ ": \(d[i])\n" | i in CIUDADES
];
