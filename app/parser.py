"""Lectura y validación de la entrada del problema del concierto."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ciudad:
    nombre: str
    x: int
    y: int


@dataclass(frozen=True)
class Instancia:
    n: int
    ciudades: tuple[Ciudad, ...]

    @property
    def m(self) -> int:
        return len(self.ciudades)


class ErrorEntrada(Exception):
    """Reúne todos los errores encontrados en la entrada."""

    def __init__(self, errores: list[str]):
        self.errores = errores
        super().__init__("\n".join(errores))


def _entero(texto: str) -> int | None:
    digitos = texto[1:] if texto.startswith(("+", "-")) else texto
    if not digitos.isdecimal():
        return None
    try:
        return int(texto)
    except ValueError:
        return None


def _leer_encabezado(
    lineas: list[str], numero: int, campo: str, errores: list[str]
) -> int | None:
    if numero > len(lineas) or not lineas[numero - 1]:
        errores.append(f"Línea {numero}: falta indicar {campo}.")
        return None

    valor = _entero(lineas[numero - 1])
    if valor is None or valor < 1:
        errores.append(f"Línea {numero}: {campo} debe ser un entero mayor o igual a 1.")
        return None
    return valor


def _leer_coordenada(
    texto: str, eje: str, nombre: str, numero: int, n: int | None, errores: list[str]
) -> int | None:
    valor = _entero(texto)
    if valor is None:
        errores.append(f'Línea {numero}: la coordenada {eje} de "{nombre}" debe ser un entero.')
    elif n is not None and not 0 <= valor <= n:
        errores.append(
            f'Línea {numero}: la coordenada {eje} de "{nombre}" es {valor}, '
            f"pero debe estar entre 0 y {n}."
        )
    elif valor < 0:
        errores.append(
            f'Línea {numero}: la coordenada {eje} de "{nombre}" es {valor}, '
            "pero debe ser mayor o igual a 0."
        )
    return valor


def parsear_entrada(texto: str) -> Instancia:
    """Lee N, M y las ciudades, conservando los números de línea originales."""
    lineas = [linea.strip() for linea in texto.rstrip().splitlines()]
    if not lineas:
        raise ErrorEntrada(["Línea 1: la entrada está vacía."])

    errores: list[str] = []
    n = _leer_encabezado(lineas, 1, "N (tamaño del valle)", errores)
    m = _leer_encabezado(lineas, 2, "M (número de ciudades)", errores)

    lineas_ciudades = lineas[2:]
    if m is not None and len(lineas_ciudades) != m:
        errores.append(
            f"Línea 2: la cantidad de líneas de ciudades debía ser {m}, "
            f"pero hay {len(lineas_ciudades)}."
        )

    ciudades: list[Ciudad] = []
    nombres: dict[str, int] = {}
    posiciones: dict[tuple[int, int], tuple[str, int]] = {}
    for numero, linea in enumerate(lineas_ciudades, start=3):
        palabras = linea.split()
        if not palabras:
            errores.append(f"Línea {numero}: la línea de ciudad está vacía.")
            continue
        if len(palabras) < 3:
            errores.append(f"Línea {numero}: indica el nombre de la ciudad y sus coordenadas X e Y.")
            continue

        nombre = " ".join(palabras[:-2])
        clave = nombre.casefold()
        primera_linea = nombres.setdefault(clave, numero)
        if primera_linea != numero:
            errores.append(
                f'Línea {numero}: el nombre "{nombre}" ya aparece en la línea {primera_linea}.'
            )

        x = _leer_coordenada(palabras[-2], "X", nombre, numero, n, errores)
        y = _leer_coordenada(palabras[-1], "Y", nombre, numero, n, errores)
        if x is None or y is None:
            continue

        otro_nombre, otra_linea = posiciones.setdefault((x, y), (nombre, numero))
        if otra_linea != numero:
            errores.append(
                f'Línea {numero}: "{nombre}" y "{otro_nombre}" (línea {otra_linea}) '
                f"comparten la posición ({x}, {y})."
            )
        ciudades.append(Ciudad(nombre, x, y))

    if errores:
        raise ErrorEntrada(errores)
    assert n is not None
    return Instancia(n, tuple(ciudades))
