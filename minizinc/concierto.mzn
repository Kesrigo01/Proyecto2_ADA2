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

% Objetivo lexicográfico (D, Δ, S, posición) codificado con pesos.
% Gecode y Chuffed usan enteros de 32 bits, así que la combinación debe ser
% menor que LIMITE. Los niveles se incluyen por prioridad mientras quepan:
%   D y Δ siempre; luego S; luego la posición (x, y).
% Lo que no cabe se omite del objetivo. Entonces la búsqueda toma, entre los
% óptimos, el de menor x y luego menor y (ver int_search más abajo).
int: LIMITE = 2147000000;
int: R = 2 * N + 1;                          % rango de D y de Δ
int: RS = 2 * N * M + 1;                     % rango de la suma
int: RP = (N + 1) * (N + 1);                 % rango de la posición
bool: con_suma = R * R <= LIMITE div RS;
bool: con_pos  = con_suma /\ R * R * RS <= LIMITE div RP;
int: KS = if con_suma then RS else 1 endif;
int: KP = if con_pos then RP else 1 endif;

var int: objetivo =
  ((dmax * R + desbalance) * KS + (if con_suma then suma else 0 endif)) * KP
  + (if con_pos then x * (N + 1) + y else 0 endif);

solve :: int_search([x, y], input_order, indomain_min)
      minimize objetivo;

output [
  "Ubicación: (\(x), \(y))\n",
  "Distancia máxima: \(dmax)\n",
  "Desbalance (max-min): \(desbalance)\n",
  "Suma de distancias: \(suma)\n",
  "Niveles del objetivo: D, desbalance" ++ (if con_suma then ", suma" else "" endif)
    ++ (if con_pos then ", posición" else "" endif) ++ "\n",
  "Distancias:\n"
] ++ [
  "  " ++ nombre[i] ++ ": \(d[i])\n" | i in CIUDADES
];
