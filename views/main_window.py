"""Ventana principal de la aplicación con menú filtrado por rol de usuario."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

from config import EMPRESA, LOGO_PATH
from controllers.auth_controller import AuthController
from controllers.gestion_controller import GestionController
from controllers.venta_controller import VentaController
from utils.generar_logo import asegurar_logo
from views.consulta_ventas_view import ConsultaVentasView
from views.estilos import (
    ACCENT,
    BG,
    NAVY,
    SIDEBAR_ACTIVE,
    SIDEBAR_BG,
    aplicar_estilos,
)
from views.gestion_views import (
    AdminSeguridadView,
    AgentesView,
    ClientesView,
    DashboardView,
    PropiedadesView,
)
from views.venta_view import VentaMaestroDetalleView


class MainWindow:
    """Ventana principal adaptada dinámicamente a los permisos del rol activo."""

    def __init__(
        self,
        auth: AuthController,
        venta_controller: VentaController,
        gestion_controller: GestionController,
    ) -> None:
        self._auth = auth
        self._venta_ctrl = venta_controller
        self._gestion_ctrl = gestion_controller
        self._cerrar_por_logout = False
        self._logo_tk: ImageTk.PhotoImage | None = None
        self._botones_menu: dict[str, tk.Button] = {}
        self._vista_actual: ttk.Frame | None = None

    def ejecutar(self) -> bool:
        """Muestra la ventana principal. Retorna True si el usuario cerró sesión para reingresar."""
        sesion = self._auth.sesion
        if sesion is None:
            return False

        self._root = tk.Tk()
        self._root.title(f"{EMPRESA.nombre} — Sistema Inmobiliario ({sesion.rol})")
        self._root.geometry("1240x760")
        self._root.minsize(1060, 660)
        self._root.configure(bg=BG)
        aplicar_estilos(self._root)

        self._root.columnconfigure(1, weight=1)
        self._root.rowconfigure(1, weight=1)

        self._construir_header()
        self._construir_sidebar()

        self._contenedor = ttk.Frame(self._root, padding=14)
        self._contenedor.grid(row=1, column=1, sticky="nsew")
        self._contenedor.columnconfigure(0, weight=1)
        self._contenedor.rowconfigure(0, weight=1)

        # Vista inicial según rol
        if self._auth.tiene_permiso("dashboard"):
            self._mostrar_modulo("dashboard")
        else:
            self._mostrar_modulo("nueva_venta")

        self._root.mainloop()
        return self._cerrar_por_logout

    def _construir_header(self) -> None:
        sesion = self._auth.sesion
        assert sesion is not None

        header = tk.Frame(self._root, bg=NAVY, height=58)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.pack_propagate(False)

        asegurar_logo(LOGO_PATH)
        if LOGO_PATH.exists():
            img = Image.open(LOGO_PATH).resize((38, 38), Image.Resampling.LANCZOS)
            self._logo_tk = ImageTk.PhotoImage(img)
            tk.Label(header, image=self._logo_tk, bg=NAVY).pack(side="left", padx=(14, 8))

        tk.Label(
            header,
            text=EMPRESA.nombre,
            font=("Segoe UI", 13, "bold"),
            fg="white",
            bg=NAVY,
        ).pack(side="left")

        tk.Button(
            header,
            text="Cerrar Sesión",
            font=("Segoe UI", 10, "bold"),
            bg="#B91C1C",
            fg="white",
            activebackground="#991B1B",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._logout,
        ).pack(side="right", padx=14)

        tk.Label(
            header,
            text=f"Usuario: {sesion.nombre_usuario}   |   Rol: {sesion.rol}",
            font=("Segoe UI", 10, "bold"),
            fg="#E2E8F0",
            bg=NAVY,
        ).pack(side="right", padx=12)

    def _construir_sidebar(self) -> None:
        sidebar = tk.Frame(self._root, bg=SIDEBAR_BG, width=230)
        sidebar.grid(row=1, column=0, sticky="ns")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="MÓDULOS DEL SISTEMA",
            font=("Segoe UI", 9, "bold"),
            fg="#94A3B8",
            bg=SIDEBAR_BG,
        ).pack(anchor="w", padx=16, pady=(18, 10))

        # Los módulos no permitidos para el rol NO se crean ni muestran en el menú
        modulos = [
            ("dashboard", "Panel General", "dashboard"),
            ("nueva_venta", "Nueva Venta (Maestro-Detalle)", "nueva_venta"),
            ("consultar_ventas", "Consulta Ventas y Reportes", "consultar_ventas"),
            ("propiedades", "Propiedades", "propiedades"),
            ("clientes", "Clientes", "clientes"),
            ("agentes", "Agentes", "agentes"),
            ("usuarios", "Usuarios, Precios y Auditoría", "usuarios"),
        ]

        for clave, etiqueta, permiso in modulos:
            if not self._auth.tiene_permiso(permiso):
                continue
            btn = tk.Button(
                sidebar,
                text=f"  {etiqueta}",
                anchor="w",
                font=("Segoe UI", 10),
                bg=SIDEBAR_BG,
                fg="white",
                activebackground=ACCENT,
                activeforeground="white",
                relief="flat",
                bd=0,
                padx=12,
                pady=10,
                cursor="hand2",
                command=lambda c=clave: self._mostrar_modulo(c),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._botones_menu[clave] = btn

    def _mostrar_modulo(self, clave: str) -> None:
        for k, btn in self._botones_menu.items():
            btn.configure(bg=SIDEBAR_ACTIVE if k == clave else SIDEBAR_BG)

        if self._vista_actual is not None:
            self._vista_actual.destroy()
            self._vista_actual = None

        if clave == "dashboard":
            vista: ttk.Frame = DashboardView(self._contenedor, self._gestion_ctrl)
        elif clave == "nueva_venta":
            vista = VentaMaestroDetalleView(self._contenedor, self._venta_ctrl)
        elif clave == "consultar_ventas":
            vista = ConsultaVentasView(self._contenedor, self._venta_ctrl, self._auth)
        elif clave == "propiedades":
            vista = PropiedadesView(self._contenedor, self._gestion_ctrl)
        elif clave == "clientes":
            vista = ClientesView(self._contenedor, self._gestion_ctrl)
        elif clave == "agentes":
            vista = AgentesView(self._contenedor, self._gestion_ctrl)
        elif clave == "usuarios":
            vista = AdminSeguridadView(self._contenedor, self._gestion_ctrl)
        else:
            return

        vista.grid(row=0, column=0, sticky="nsew")
        self._vista_actual = vista

    def _logout(self) -> None:
        self._auth.cerrar_sesion()
        self._cerrar_por_logout = True
        self._root.destroy()
