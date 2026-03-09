import tkinter as tk


class LeftToolbar(tk.Frame):
    """Barre d'outils verticale à gauche."""

    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, bg="#333333", width=160, **kwargs)
        self.app = app
        self.pack_propagate(False)

        # ── Section Fichiers ──
        self._section("Fichiers")
        self._btn("Ouvrir image", app.open_image)
        self._btn("Ouvrir dossier", app.open_folder)
        self._btn("Enregistrer", app.save_image)
        self._btn("Enregistrer sous", app.save_as)

        # ── Section Navigation ──
        self._section("Navigation")
        nav_frame = tk.Frame(self, bg="#333333")
        nav_frame.pack(fill="x", padx=5, pady=2)
        tk.Button(nav_frame, text="< Préc.", command=app.prev_image,
                  bg="#555555", fg="white", relief="flat", width=7).pack(side="left", padx=2)
        tk.Button(nav_frame, text="Suiv. >", command=app.next_image,
                  bg="#555555", fg="white", relief="flat", width=7).pack(side="right", padx=2)

        # ── Section Zoom ──
        self._section("Zoom")
        zoom_frame = tk.Frame(self, bg="#333333")
        zoom_frame.pack(fill="x", padx=5, pady=2)
        tk.Button(zoom_frame, text="+", command=app.zoom_in,
                  bg="#555555", fg="white", relief="flat", width=4).pack(side="left", padx=2)
        tk.Button(zoom_frame, text="Adapter", command=app.zoom_fit,
                  bg="#555555", fg="white", relief="flat", width=6).pack(side="left", padx=2)
        tk.Button(zoom_frame, text="-", command=app.zoom_out,
                  bg="#555555", fg="white", relief="flat", width=4).pack(side="right", padx=2)

        # ── Section Traitements ──
        self._section("Traitements")
        self._btn("Redimensionner", app.resize_dialog)
        self._btn("Recadrer", app.crop_dialog)
        self._btn("Pivoter 90°", app.rotate_90)

        # ── Section Filtres ──
        self._section("Filtres")
        self._btn("Niveaux de gris", lambda: app.apply_filter("gris"))
        self._btn("Flou", lambda: app.apply_filter("flou"))
        self._btn("Netteté", lambda: app.apply_filter("nettete"))
        self._btn("Contraste", lambda: app.apply_filter("contraste"))
        self._btn("Luminosité", lambda: app.apply_filter("luminosite"))
        self._btn("Inversion", lambda: app.apply_filter("inversion"))
        self._btn("Autocontraste", lambda: app.apply_filter("autocontraste"))

        # ── Réinitialiser ──
        tk.Frame(self, bg="#555555", height=1).pack(fill="x", padx=10, pady=8)
        self._btn("Réinitialiser image", app.reset_image, bg="#8b0000")

        # ── Thème ──
        tk.Frame(self, bg="#555555", height=1).pack(fill="x", padx=10, pady=4)
        self._btn("Thème sombre/clair", app.toggle_theme, bg="#37474f")

    def _section(self, title):
        lbl = tk.Label(self, text=title, font=("Arial", 9, "bold"),
                       bg="#333333", fg="#90caf9", anchor="w")
        lbl.pack(fill="x", padx=10, pady=(10, 2))

    def _btn(self, text, command, bg="#444444"):
        btn = tk.Button(self, text=text, command=command,
                        bg=bg, fg="white", relief="flat",
                        font=("Arial", 9), anchor="w", padx=10)
        btn.pack(fill="x", padx=5, pady=1)
