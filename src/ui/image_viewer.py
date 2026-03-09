import tkinter as tk
from PIL import Image, ImageTk


class ImageViewer(tk.Frame):
    """Zone centrale d'affichage d'image avec zoom et adaptation."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#2b2b2b", **kwargs)
        self.parent = parent

        # Image state
        self.original_image = None   # PIL Image (original)
        self.display_image = None    # PIL Image (resized for display)
        self.tk_image = None         # ImageTk.PhotoImage (for canvas)
        self.zoom_level = 1.0

        # Header label : index
        self.header = tk.Label(
            self, text="Aucune image", font=("Arial", 10),
            bg="#2b2b2b", fg="#aaaaaa", anchor="center"
        )
        self.header.pack(fill="x", pady=(5, 0))

        # Canvas
        self.canvas = tk.Canvas(self, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        # Bind events
        self.canvas.bind("<Configure>", lambda e: self._refresh())
        self.canvas.bind("<MouseWheel>", self._on_scroll)       # macOS / Windows
        self.canvas.bind("<Button-4>", self._on_scroll_up)      # Linux
        self.canvas.bind("<Button-5>", self._on_scroll_down)     # Linux

    def set_image(self, pil_image, label_text=""):
        """Charge une nouvelle image PIL et l'affiche."""
        self.original_image = pil_image
        self.zoom_level = 1.0
        if label_text:
            self.header.config(text=label_text)
        self._refresh()

    def _refresh(self):
        """Recalcule et affiche l'image selon le zoom et la taille du canvas."""
        if not self.original_image:
            return

        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 10 or ch < 10:
            return

        iw, ih = self.original_image.size

        # Calcul du ratio d'adaptation
        fit_ratio = min(cw / iw, ch / ih, 1.0)
        ratio = fit_ratio * self.zoom_level

        new_w = max(1, int(iw * ratio))
        new_h = max(1, int(ih * ratio))

        self.display_image = self.original_image.copy()
        self.display_image = self.display_image.resize((new_w, new_h), Image.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(self.display_image)

        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, anchor="center", image=self.tk_image)

    # ── Zoom ──
    def zoom_in(self):
        self.zoom_level = min(self.zoom_level * 1.25, 5.0)
        self._refresh()

    def zoom_out(self):
        self.zoom_level = max(self.zoom_level / 1.25, 0.1)
        self._refresh()

    def zoom_fit(self):
        self.zoom_level = 1.0
        self._refresh()

    def _on_scroll(self, event):
        if event.delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()

    def _on_scroll_up(self, event):
        self.zoom_in()

    def _on_scroll_down(self, event):
        self.zoom_out()

    def clear(self):
        self.original_image = None
        self.tk_image = None
        self.canvas.delete("all")
        self.header.config(text="Aucune image")
