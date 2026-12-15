"""Estilos visuales y componentes reutilizables para Tkinter/ttk."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Sequence

NAVY = "#1B365D"
NAVY_DARK = "#122643"
ACCENT = "#2E86AB"
BG = "#F4F6F9"
CARD = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"
BORDER = "#CBD5E1"
SUCCESS = "#15803D"
DANGER = "#B91C1C"
SIDEBAR_BG = "#162A47"
SIDEBAR_ACTIVE = "#2E86AB"


def aplicar_estilos(root: tk.Misc) -> None:
    """Configura el tema ttk y estilos corporativos globales."""
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", font=("Segoe UI", 10), background=BG, foreground=TEXT)
    style.configure("Card.TFrame", background=CARD, relief="flat")
    style.configure("Sidebar.TFrame", background=SIDEBAR_BG)
    style.configure("Header.TFrame", background=NAVY)

    style.configure("Title.TLabel", font=("Segoe UI", 15, "bold"), foreground=NAVY, background=BG)
    style.configure("CardTitle.TLabel", font=("Segoe UI", 12, "bold"), foreground=NAVY, background=CARD)
    style.configure("Card.TLabel", background=CARD, foreground=TEXT)
    style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 9))
    style.configure("Total.TLabel", background=CARD, foreground=NAVY, font=("Segoe UI", 13, "bold"))

    style.configure(
        "Card.TLabelframe",
        background=CARD,
        bordercolor=BORDER,
        relief="solid",
    )
    style.configure(
        "Card.TLabelframe.Label",
        background=CARD,
        foreground=NAVY,
        font=("Segoe UI", 10, "bold"),
    )

    style.configure(
        "Primary.TButton",
        background=NAVY,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=(12, 6),
    )
    style.map("Primary.TButton", background=[("active", ACCENT)])

    style.configure(
        "Success.TButton",
        background=SUCCESS,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=(12, 6),
    )
    style.map("Success.TButton", background=[("active", "#166534")])

    style.configure(
        "Danger.TButton",
        background=DANGER,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=(12, 6),
    )
    style.map("Danger.TButton", background=[("active", "#991B1B")])

    style.configure(
        "Accent.TButton",
        background=ACCENT,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=(10, 5),
    )
    style.map("Accent.TButton", background=[("active", NAVY)])

    style.configure(
        "Treeview",
        background="white",
        fieldbackground="white",
        foreground=TEXT,
        rowheight=26,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Treeview.Heading",
        background=NAVY,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=(6, 5),
    )
    style.map("Treeview.Heading", background=[("active", ACCENT)])
    style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])


def crear_treeview(
    parent: tk.Widget,
    columnas: Sequence[str],
    encabezados: Sequence[str],
    anchos: Sequence[int],
    alineaciones: Sequence[str] | None = None,
    height: int = 8,
) -> ttk.Treeview:
    """Crea un Treeview con barras de desplazamiento vertical y horizontal."""
    contenedor = ttk.Frame(parent, style="Card.TFrame")
    contenedor.columnconfigure(0, weight=1)
    contenedor.rowconfigure(0, weight=1)

    tree = ttk.Treeview(
        contenedor, columns=columnas, show="headings", height=height, selectmode="browse"
    )
    for idx, col in enumerate(columnas):
        anchor = alineaciones[idx] if alineaciones else "w"
        tree.heading(col, text=encabezados[idx])
        tree.column(col, width=anchos[idx], anchor=anchor, minwidth=60)

    vsb = ttk.Scrollbar(contenedor, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(contenedor, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    tree._contenedor_frame = contenedor  # type: ignore[attr-defined]
    return tree
