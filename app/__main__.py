"""Punto de entrada: `python3 -m app` abre la interfaz gráfica."""

import tkinter as tk

from app.generador import generar_minizinc
from app.gui import AppConcierto
from app.parser import Instancia, parsear_entrada


def generar(instancia: Instancia) -> str:
    """Adapta la Instancia del parser a la firma del generador (n, [(nombre, x, y)])."""
    ciudades = [(c.nombre, c.x, c.y) for c in instancia.ciudades]
    return generar_minizinc(instancia.n, ciudades)


def main() -> None:
    root = tk.Tk()
    AppConcierto(root, parsear_entrada, generar)
    root.mainloop()


if __name__ == "__main__":
    main()
