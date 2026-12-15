"""Pantalla de inicio de sesión previa a la ventana principal."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

from config import EMPRESA, LOGO_PATH
from controllers.auth_controller import AuthController
from database.conexion import DatabaseError
from models.usuario_model import UsuarioSesion
from utils.generar_logo import asegurar_logo
from views.estilos import ACCENT, BG, CARD, MUTED, NAVY, aplicar_estilos


class LoginView:
    """Ventana modal de autenticación de usuarios."""

    def __init__(self, auth_controller: AuthController) -> None:
        self._auth = auth_controller
        self._sesion: UsuarioSesion | None = None
        self._logo_tk: ImageTk.PhotoImage | None = None

    def mostrar(self) -> UsuarioSesion | None:
        """Muestra el formulario de login y retorna la sesión si fue exitosa."""
        root = tk.Tk()
        root.title(f"Iniciar Sesión — {EMPRESA.nombre}")
        root.configure(bg=BG)
        root.resizable(False, False)
        aplicar_estilos(root)

        ancho, alto = 440, 480
        x = (root.winfo_screenwidth() - ancho) // 2
        y = (root.winfo_screenheight() - alto) // 2
        root.geometry(f"{ancho}x{alto}+{x}+{y}")

        card = tk.Frame(root, bg=CARD, bd=0, highlightthickness=1, highlightbackground="#CBD5E1")
        card.pack(fill="both", expand=True, padx=24, pady=24)

        # Logotipo
        asegurar_logo(LOGO_PATH)
        if LOGO_PATH.exists():
            img = Image.open(LOGO_PATH).resize((86, 86), Image.Resampling.LANCZOS)
            self._logo_tk = ImageTk.PhotoImage(img)
            tk.Label(card, image=self._logo_tk, bg=CARD).pack(pady=(22, 8))

        tk.Label(
            card,
            text=EMPRESA.nombre,
            font=("Segoe UI", 15, "bold"),
            fg=NAVY,
            bg=CARD,
        ).pack()
        tk.Label(
            card,
            text=EMPRESA.eslogan,
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=CARD,
        ).pack(pady=(2, 18))

        form = tk.Frame(card, bg=CARD)
        form.pack(fill="x", padx=32)

        tk.Label(
            form, text="Usuario", font=("Segoe UI", 10, "bold"), fg=NAVY, bg=CARD
        ).pack(anchor="w")
        var_usuario = tk.StringVar()
        entry_usuario = ttk.Entry(form, textvariable=var_usuario, font=("Segoe UI", 11))
        entry_usuario.pack(fill="x", pady=(4, 12), ipady=4)

        tk.Label(
            form, text="Contraseña", font=("Segoe UI", 10, "bold"), fg=NAVY, bg=CARD
        ).pack(anchor="w")
        var_password = tk.StringVar()
        entry_pass = ttk.Entry(
            form, textvariable=var_password, show="•", font=("Segoe UI", 11)
        )
        entry_pass.pack(fill="x", pady=(4, 6), ipady=4)

        var_mostrar = tk.BooleanVar(value=False)

        def toggle_pass() -> None:
            entry_pass.configure(show="" if var_mostrar.get() else "•")

        ttk.Checkbutton(
            form,
            text="Mostrar contraseña",
            variable=var_mostrar,
            command=toggle_pass,
        ).pack(anchor="w", pady=(0, 14))

        lbl_estado = tk.Label(form, text="", fg="#B91C1C", bg=CARD, font=("Segoe UI", 9))
        lbl_estado.pack(fill="x", pady=(0, 6))

        def intentar_login(_event=None) -> None:
            lbl_estado.configure(text="")
            try:
                sesion = self._auth.iniciar_sesion(var_usuario.get(), var_password.get())
                self._sesion = sesion
                root.destroy()
            except ValueError as exc:
                lbl_estado.configure(text=str(exc))
            except DatabaseError as exc:
                messagebox.showerror(
                    "Error de conexión",
                    f"No se pudo conectar a la base de datos MySQL:\n{exc}",
                    parent=root,
                )

        btn = ttk.Button(
            form,
            text="Ingresar al Sistema",
            style="Primary.TButton",
            command=intentar_login,
        )
        btn.pack(fill="x", pady=(4, 12))

        tk.Label(
            card,
            text="Autenticación segura PBKDF2-HMAC-SHA256 | Control por roles",
            font=("Segoe UI", 9),
            fg=ACCENT,
            bg=CARD,
        ).pack(side="bottom", pady=12)

        entry_usuario.bind("<Return>", lambda _e: entry_pass.focus_set())
        entry_pass.bind("<Return>", intentar_login)
        entry_usuario.focus_set()

        root.mainloop()
        return self._sesion
