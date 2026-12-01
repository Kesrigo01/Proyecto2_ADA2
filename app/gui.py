"""Interfaz gráfica (Tkinter) de «¿Dónde pongo mi concierto?».

La aplicación NO resuelve el problema: muestra la entrada interpretada y genera
el código MiniZinc para copiarlo y pegarlo en el IDE de MiniZinc.

Las funciones de parseo y de generación se reciben por inyección, de modo que
este módulo no depende de `app.parser` ni de `app.generador` y puede probarse
con dobles de prueba.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, font as tkfont, ttk
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:  # solo para anotaciones; gui.py no exige que parser.py exista
    from app.parser import Instancia


EJEMPLO = """12
5
Palmira 2 3
Cali 10 2
Buga 11 0
Tulua 0 3
RioFrio 1 2
"""

# Paleta sobria, de alto contraste.
FONDO = "#f4f5f7"
SUPERFICIE = "#ffffff"
BORDE = "#d0d4db"
TEXTO = "#1f2328"
TEXTO_SUAVE = "#5b6270"
ACENTO = "#1f5fbf"
ACENTO_ACTIVO = "#174a96"
ERROR_FONDO = "#fdecec"
ERROR_BORDE = "#e5a5a5"
ERROR_TEXTO = "#8a1c1c"
OK_TEXTO = "#1d6b34"

RETARDO_PREVIA_MS = 400  # debounce de la vista previa al escribir
RETARDO_ESTADO_MS = 4000  # tiempo que dura un aviso en la barra de estado

_MONO_PREFERIDAS = (
    "JetBrains Mono",
    "Cascadia Mono",
    "Fira Code",
    "Source Code Pro",
    "DejaVu Sans Mono",
    "Liberation Mono",
    "Consolas",
    "Menlo",
)


def _fuente_mono(root: tk.Misc, tam: int) -> tkfont.Font:
    disponibles = set(tkfont.families(root))
    for familia in _MONO_PREFERIDAS:
        if familia in disponibles:
            return tkfont.Font(root=root, family=familia, size=tam)
    base = tkfont.nametofont("TkFixedFont", root=root).actual()
    return tkfont.Font(root=root, family=base["family"], size=tam)


class AppConcierto:
    """Ventana principal.

    `parsear(texto) -> Instancia` debe lanzar una excepción con atributo
    `.errores` (lista de mensajes) cuando la entrada es inválida.
    `generar(instancia) -> str` devuelve el código .mzn completo.
    """

    def __init__(
        self,
        root: tk.Tk,
        parsear: Callable[[str], "Instancia"],
        generar: Callable[["Instancia"], str],
    ) -> None:
        self.root = root
        self._parsear = parsear
        self._generar = generar
        self._id_previa: str | None = None
        self._id_estado: str | None = None
        self._salida_vigente = False  # la salida corresponde al texto actual
        self._errores_actuales: list[str] = []

        root.title("¿Dónde pongo mi concierto? — Generador MiniZinc")
        root.geometry("1180x720")
        root.minsize(860, 540)
        root.configure(background=FONDO)

        self._configurar_estilos()
        self._construir()
        self._atajos()

        self.cargar_texto(EJEMPLO)
        self.previsualizar()
        self.estado("Ejemplo cargado. Pulsa «Solucionar problema» para generar el código.")

    # ------------------------------------------------------------------ estilo
    def _configurar_estilos(self) -> None:
        base = tkfont.nametofont("TkDefaultFont", root=self.root)
        base.configure(size=11)
        tkfont.nametofont("TkTextFont", root=self.root).configure(size=11)
        tkfont.nametofont("TkHeadingFont", root=self.root).configure(size=11, weight="bold")
        familia = base.actual()["family"]
        self.f_titulo = tkfont.Font(root=self.root, family=familia, size=17, weight="bold")
        self.f_subtitulo = tkfont.Font(root=self.root, family=familia, size=11)
        self.f_seccion = tkfont.Font(root=self.root, family=familia, size=12, weight="bold")
        self.f_dato = tkfont.Font(root=self.root, family=familia, size=11, weight="bold")
        self.f_mono = _fuente_mono(self.root, 12)

        s = ttk.Style(self.root)
        if "clam" in s.theme_names():
            s.theme_use("clam")
        s.configure(".", background=FONDO, foreground=TEXTO)
        s.configure("TFrame", background=FONDO)
        s.configure("Tarjeta.TFrame", background=SUPERFICIE, relief="solid",
                    borderwidth=1, bordercolor=BORDE)
        s.configure("TLabel", background=FONDO, foreground=TEXTO)
        s.configure("Tarjeta.TLabel", background=SUPERFICIE)
        s.configure("Titulo.TLabel", font=self.f_titulo)
        s.configure("Subtitulo.TLabel", font=self.f_subtitulo, foreground=TEXTO_SUAVE)
        s.configure("Seccion.TLabel", background=SUPERFICIE, font=self.f_seccion)
        s.configure("Pista.TLabel", background=SUPERFICIE, foreground=TEXTO_SUAVE)
        s.configure("Dato.TLabel", background=SUPERFICIE, font=self.f_dato)
        s.configure("Estado.TLabel", background=FONDO, foreground=TEXTO_SUAVE,
                    padding=(14, 6))

        s.configure("TButton", padding=(12, 6))
        s.configure("Primario.TButton", padding=(18, 9), foreground="#ffffff",
                    background=ACENTO, bordercolor=ACENTO, font=self.f_dato)
        s.map("Primario.TButton",
              background=[("pressed", ACENTO_ACTIVO), ("active", ACENTO_ACTIVO)],
              bordercolor=[("active", ACENTO_ACTIVO)])

        s.configure("Treeview", rowheight=26, background=SUPERFICIE,
                    fieldbackground=SUPERFICIE, bordercolor=BORDE)
        s.configure("Treeview.Heading", padding=(8, 5))
        s.configure("TPanedwindow", background=FONDO)

    def _area_texto(self, padre: tk.Misc, **kw) -> tk.Text:
        return tk.Text(
            padre, font=self.f_mono, wrap="none", undo=True,
            background=SUPERFICIE, foreground=TEXTO, insertbackground=TEXTO,
            selectbackground="#cfe0fa", selectforeground=TEXTO,
            relief="flat", borderwidth=0, highlightthickness=1,
            highlightbackground=BORDE, highlightcolor=ACENTO,
            padx=10, pady=8, **kw,
        )

    @staticmethod
    def _con_barras(padre: tk.Misc, widget: tk.Widget, fila: int) -> None:
        sy = ttk.Scrollbar(padre, orient="vertical", command=widget.yview)
        sx = ttk.Scrollbar(padre, orient="horizontal", command=widget.xview)
        widget.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        widget.grid(row=fila, column=0, sticky="nsew")
        sy.grid(row=fila, column=1, sticky="ns")
        sx.grid(row=fila + 1, column=0, sticky="ew")

    # ------------------------------------------------------------- estructura
    def _construir(self) -> None:
        r = self.root
        r.columnconfigure(0, weight=1)
        r.rowconfigure(1, weight=1)

        cab = ttk.Frame(r, padding=(18, 14, 18, 8))
        cab.grid(row=0, column=0, sticky="ew")
        cab.columnconfigure(0, weight=1)
        ttk.Label(cab, text="¿Dónde pongo mi concierto?", style="Titulo.TLabel").grid(
            row=0, column=0, sticky="w")
        ttk.Label(
            cab, style="Subtitulo.TLabel",
            text="Escribe o carga la entrada, revisa cómo se interpretó y genera el "
                 "modelo para resolverlo en MiniZinc.",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))
        self.btn_solucionar = ttk.Button(
            cab, text="Solucionar problema", style="Primario.TButton",
            command=self.solucionar)
        self.btn_solucionar.grid(row=0, column=1, rowspan=2, sticky="e")

        panel = ttk.PanedWindow(r, orient="horizontal")
        panel.grid(row=1, column=0, sticky="nsew", padx=18, pady=(4, 0))

        izq = ttk.PanedWindow(panel, orient="vertical")
        panel.add(izq, weight=1)
        izq.add(self._construir_entrada(izq), weight=3)
        izq.add(self._construir_vista(izq), weight=2)
        panel.add(self._construir_salida(panel), weight=1)

        self.lbl_estado = ttk.Label(r, text="", style="Estado.TLabel", anchor="w")
        self.lbl_estado.grid(row=2, column=0, sticky="ew")

    def _tarjeta(self, padre: tk.Misc, titulo: str, pista: str) -> ttk.Frame:
        marco = ttk.Frame(padre, padding=4)
        tarjeta = ttk.Frame(marco, style="Tarjeta.TFrame", padding=(14, 12))
        tarjeta.pack(fill="both", expand=True)
        tarjeta.columnconfigure(0, weight=1)
        cab = ttk.Frame(tarjeta, style="Tarjeta.TFrame", borderwidth=0)
        cab.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        cab.columnconfigure(0, weight=1)
        ttk.Label(cab, text=titulo, style="Seccion.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(cab, text=pista, style="Pista.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))
        marco.cabecera = cab  # type: ignore[attr-defined]
        marco.cuerpo = tarjeta  # type: ignore[attr-defined]
        return marco

    def _construir_entrada(self, padre: tk.Misc) -> ttk.Frame:
        marco = self._tarjeta(
            padre, "Entrada",
            "N, luego M, luego M líneas «nombre x y»")
        botones = ttk.Frame(marco.cabecera, style="Tarjeta.TFrame", borderwidth=0)
        botones.grid(row=0, column=1, sticky="e")
        ttk.Button(botones, text="Abrir archivo…", command=self.abrir_archivo).pack(
            side="left", padx=(0, 6))
        ttk.Button(botones, text="Cargar ejemplo", command=self.cargar_ejemplo).pack(
            side="left")

        c = marco.cuerpo
        c.rowconfigure(1, weight=1)
        self.entrada = self._area_texto(c, height=10, width=40)
        self._con_barras(c, self.entrada, fila=1)
        self.entrada.bind("<<Modified>>", self._al_modificar)

        # Panel de errores: visible solo cuando la entrada es inválida.
        self.marco_errores = tk.Frame(c, background=ERROR_FONDO,
                                      highlightthickness=1,
                                      highlightbackground=ERROR_BORDE)
        self.marco_errores.columnconfigure(0, weight=1)
        self.lbl_errores = tk.Label(
            self.marco_errores, background=ERROR_FONDO, foreground=ERROR_TEXTO,
            font=self.f_dato, anchor="w", text="")
        self.lbl_errores.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 2))
        self.errores = tk.Text(
            self.marco_errores, font=self.f_mono, height=4, wrap="word",
            background=ERROR_FONDO, foreground=ERROR_TEXTO, relief="flat",
            borderwidth=0, highlightthickness=0, padx=10, pady=4)
        self.errores.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self._solo_lectura(self.errores)
        return marco

    def _construir_vista(self, padre: tk.Misc) -> ttk.Frame:
        marco = self._tarjeta(padre, "Entrada interpretada",
                              "Así se leyó el texto de la izquierda")
        resumen = ttk.Frame(marco.cabecera, style="Tarjeta.TFrame", borderwidth=0)
        resumen.grid(row=0, column=1, sticky="e")
        ttk.Label(resumen, text="N =", style="Pista.TLabel").pack(side="left")
        self.lbl_n = ttk.Label(resumen, text="—", style="Dato.TLabel", width=5)
        self.lbl_n.pack(side="left", padx=(4, 14))
        ttk.Label(resumen, text="M =", style="Pista.TLabel").pack(side="left")
        self.lbl_m = ttk.Label(resumen, text="—", style="Dato.TLabel", width=5)
        self.lbl_m.pack(side="left", padx=(4, 0))

        c = marco.cuerpo
        c.rowconfigure(1, weight=1)
        self.tabla = ttk.Treeview(c, columns=("num", "ciudad", "x", "y"),
                                  show="headings", height=6, selectmode="browse")
        for col, titulo, ancho, ancla, estira in (
            ("num", "#", 48, "e", False),
            ("ciudad", "Ciudad", 220, "w", True),
            ("x", "X", 70, "e", False),
            ("y", "Y", 70, "e", False),
        ):
            self.tabla.heading(col, text=titulo, anchor=ancla)
            self.tabla.column(col, width=ancho, minwidth=40, anchor=ancla, stretch=estira)
        sy = ttk.Scrollbar(c, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=sy.set)
        self.tabla.grid(row=1, column=0, sticky="nsew")
        sy.grid(row=1, column=1, sticky="ns")
        return marco

    def _construir_salida(self, padre: tk.Misc) -> ttk.Frame:
        marco = self._tarjeta(padre, "Código MiniZinc",
                              "Cópialo y pégalo en el IDE de MiniZinc para resolver")
        self.btn_copiar = ttk.Button(marco.cabecera, text="Copiar", command=self.copiar,
                                     state="disabled")
        self.btn_copiar.grid(row=0, column=1, sticky="e")
        c = marco.cuerpo
        c.rowconfigure(1, weight=1)
        self.salida = self._area_texto(c, height=10, width=44)
        self._con_barras(c, self.salida, fila=1)
        self._solo_lectura(self.salida)
        self._poner_texto(self.salida, "")
        return marco

    def _atajos(self) -> None:
        def solucionar(_e: tk.Event) -> str:
            self.solucionar()
            return "break"

        def abrir(_e: tk.Event) -> str:
            self.abrir_archivo()
            return "break"

        # Se enlazan también en el área de entrada para que «break» evite que la
        # clase Text inserte un salto de línea (Ctrl+Enter, Ctrl+O).
        for w in (self.root, self.entrada):
            for sec in ("<Control-Return>", "<Control-KP_Enter>", "<F5>"):
                w.bind(sec, solucionar)
            w.bind("<Control-o>", abrir)
        self.salida.bind("<Control-a>", lambda _e: self._seleccionar_todo(self.salida))
        self.entrada.bind("<Control-a>", lambda _e: self._seleccionar_todo(self.entrada))

    # ---------------------------------------------------------- utilidades Tk
    @staticmethod
    def _solo_lectura(widget: tk.Text) -> None:
        """Deja el texto seleccionable y copiable, pero no editable."""
        permitidas = {"Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next"}

        def filtrar(evento: tk.Event) -> str | None:
            ctrl = bool(evento.state & 0x4)
            if ctrl and evento.keysym.lower() in {"c", "a", "insert"}:
                return None
            if evento.keysym in permitidas or evento.keysym.startswith(("Shift", "Control")):
                return None
            return "break"

        widget.bind("<Key>", filtrar)
        for virtual in ("<<Paste>>", "<<Cut>>", "<<Clear>>", "<<PasteSelection>>"):
            widget.bind(virtual, lambda _e: "break")

    @staticmethod
    def _poner_texto(widget: tk.Text, texto: str) -> None:
        widget.delete("1.0", "end")
        widget.insert("1.0", texto)
        widget.edit_reset()

    @staticmethod
    def _seleccionar_todo(widget: tk.Text) -> str:
        widget.tag_add("sel", "1.0", "end-1c")
        widget.mark_set("insert", "1.0")
        return "break"

    def estado(self, mensaje: str, color: str = TEXTO_SUAVE) -> None:
        """Muestra un aviso discreto en la barra de estado."""
        if self._id_estado is not None:
            self.root.after_cancel(self._id_estado)
            self._id_estado = None
        self.lbl_estado.configure(text=mensaje, foreground=color)

    def _estado_temporal(self, mensaje: str, color: str = OK_TEXTO) -> None:
        self.estado(mensaje, color)
        self._id_estado = self.root.after(
            RETARDO_ESTADO_MS, lambda: self.estado(self._mensaje_reposo()))

    def _mensaje_reposo(self) -> str:
        if self._salida_vigente:
            return "Código listo para copiar."
        return "Pulsa «Solucionar problema» (Ctrl+Enter) para generar el código."

    # --------------------------------------------------------- lógica de flujo
    def texto_entrada(self) -> str:
        return self.entrada.get("1.0", "end-1c")

    def cargar_texto(self, texto: str) -> None:
        """Reemplaza el contenido del área de entrada."""
        self._poner_texto(self.entrada, texto)

    def cargar_ejemplo(self) -> None:
        self.cargar_texto(EJEMPLO)
        self.previsualizar()
        self.estado("Ejemplo cargado (N = 12, 5 ciudades).")

    def abrir_archivo(self) -> None:
        ruta = filedialog.askopenfilename(
            parent=self.root, title="Abrir entrada",
            filetypes=[("Texto", "*.txt"), ("Todos los archivos", "*")])
        if not ruta:
            return
        try:
            with open(ruta, "rb") as f:
                datos = f.read()
        except OSError as exc:
            self.estado(f"No se pudo abrir el archivo: {exc.strerror or exc}", ERROR_TEXTO)
            return
        try:
            texto = datos.decode("utf-8-sig")
        except UnicodeDecodeError:
            texto = datos.decode("latin-1")
        self.cargar_texto(texto)
        self.previsualizar()
        self.estado(f"Archivo cargado: {ruta}")

    def _interpretar(self) -> "Instancia | None":
        """Parsea la entrada y actualiza tabla y errores. Devuelve la instancia o None."""
        try:
            instancia = self._parsear(self.texto_entrada())
        except Exception as exc:  # noqa: BLE001 — se muestra todo al usuario
            errores = getattr(exc, "errores", None)
            if not errores:
                errores = [f"Error inesperado al leer la entrada: {exc}"]
            self._mostrar_errores(list(errores))
            self._llenar_tabla(None)
            return None
        self._mostrar_errores([])
        self._llenar_tabla(instancia)
        return instancia

    def previsualizar(self) -> None:
        """Actualiza la vista de la entrada sin generar código."""
        self._id_previa = None
        self._interpretar()

    def solucionar(self) -> None:
        """Valida la entrada y, si es correcta, genera el código MiniZinc."""
        if self._id_previa is not None:
            self.root.after_cancel(self._id_previa)
            self._id_previa = None
        instancia = self._interpretar()
        if instancia is None:
            self._limpiar_salida()
            n = len(self._errores_actuales)
            self.estado(
                f"La entrada tiene {n} error{'es' if n != 1 else ''}; corrígelos y vuelve a intentar.",
                ERROR_TEXTO)
            return
        try:
            codigo = self._generar(instancia)
        except Exception as exc:  # noqa: BLE001
            self._limpiar_salida()
            self._mostrar_errores([f"No se pudo generar el código MiniZinc: {exc}"])
            self.estado("Falló la generación del código.", ERROR_TEXTO)
            return
        self._poner_texto(self.salida, codigo)
        self._salida_vigente = True
        self.btn_copiar.configure(state="normal")
        self._estado_temporal("Código MiniZinc generado. Cópialo y pégalo en MiniZinc.")

    def copiar(self) -> None:
        """Copia el código generado al portapapeles."""
        codigo = self.salida.get("1.0", "end-1c")
        if not codigo:
            self.estado("No hay código para copiar todavía.", ERROR_TEXTO)
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(codigo)
        self.root.update_idletasks()
        lineas = codigo.count("\n") + (0 if codigo.endswith("\n") else 1)
        self._estado_temporal(f"✓ Copiado al portapapeles ({lineas} líneas).")

    # --------------------------------------------------------- piezas visuales
    def _limpiar_salida(self) -> None:
        self._poner_texto(self.salida, "")
        self._salida_vigente = False
        self.btn_copiar.configure(state="disabled")

    def _llenar_tabla(self, instancia: "Instancia | None") -> None:
        self.tabla.delete(*self.tabla.get_children())
        if instancia is None:
            self.lbl_n.configure(text="—")
            self.lbl_m.configure(text="—")
            return
        self.lbl_n.configure(text=str(instancia.n))
        self.lbl_m.configure(text=str(instancia.m))
        for i, ciudad in enumerate(instancia.ciudades, start=1):
            self.tabla.insert("", "end", values=(i, ciudad.nombre, ciudad.x, ciudad.y))

    def _mostrar_errores(self, errores: list[str]) -> None:
        self._errores_actuales = errores
        if not errores:
            self.marco_errores.grid_remove()
            return
        n = len(errores)
        self.lbl_errores.configure(
            text=f"La entrada no es válida — {n} error{'es' if n != 1 else ''}:")
        self._poner_texto(self.errores, "\n".join(f"• {e}" for e in errores))
        self.errores.configure(height=min(max(n, 1), 8))
        self.marco_errores.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))

    def _al_modificar(self, _evento: tk.Event) -> None:
        if not self.entrada.edit_modified():
            return
        self.entrada.edit_modified(False)
        if self._salida_vigente:
            self._salida_vigente = False
            self.estado("La entrada cambió: pulsa «Solucionar problema» para regenerar el código.")
        if self._id_previa is not None:
            self.root.after_cancel(self._id_previa)
        self._id_previa = self.root.after(RETARDO_PREVIA_MS, self.previsualizar)
