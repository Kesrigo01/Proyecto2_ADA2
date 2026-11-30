"""Punto de entrada: `python3 -m app` abre la interfaz gráfica."""

import tkinter as tk

from app.generador import generar_minizinc
from app.gui import AppConcierto
from app.parser import parsear_entrada


def main() -> None:
    root = tk.Tk()
    AppConcierto(root, parsear_entrada, generar_minizinc)
    root.mainloop()


if __name__ == "__main__":
    main()
