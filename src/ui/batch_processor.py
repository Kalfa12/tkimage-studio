import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from PIL import Image

from src.core.image_processor import ImageProcessor


class BatchProcessorDialog(tk.Toplevel):
    """Dialogue pour appliquer des traitements par lot."""

    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title("Traitement par lot (Bulk Edit)")
        self.geometry("450x450")
        self.configure(bg="#2d2d2d")
        self.transient(app.root)
        self.grab_set()

        self.source_dir = tk.StringVar()
        if app.file_manager.current_path:
            self.source_dir.set(os.path.dirname(app.file_manager.current_path))
        self.dest_dir = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        fg_color = "#e0e0e0"
        bg_color = "#2d2d2d"

        # ── Dossiers ──
        f_dir = tk.LabelFrame(self, text="  Dossiers  ", bg=bg_color, fg=fg_color)
        f_dir.pack(fill="x", padx=10, pady=10)

        tk.Label(f_dir, text="Source :", bg=bg_color, fg=fg_color).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(f_dir, textvariable=self.source_dir, width=30, bg="#3a3a3a", fg="white").grid(row=0, column=1, padx=5, pady=5)
        tk.Button(f_dir, text="...", command=self._pick_source, bg="#444", fg="white").grid(row=0, column=2, padx=5, pady=5)

        tk.Label(f_dir, text="Destination :", bg=bg_color, fg=fg_color).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(f_dir, textvariable=self.dest_dir, width=30, bg="#3a3a3a", fg="white").grid(row=1, column=1, padx=5, pady=5)
        tk.Button(f_dir, text="...", command=self._pick_dest, bg="#444", fg="white").grid(row=1, column=2, padx=5, pady=5)

        # ── Opérations ──
        f_ops = tk.LabelFrame(self, text="  Opérations à appliquer  ", bg=bg_color, fg=fg_color)
        f_ops.pack(fill="x", padx=10, pady=5)

        # Resize
        self.do_resize = tk.BooleanVar()
        tk.Checkbutton(f_ops, text="Redimensionner à :", variable=self.do_resize, bg=bg_color, fg=fg_color, selectcolor="#444").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.resize_val = tk.StringVar(value="800x600")
        tk.Entry(f_ops, textvariable=self.resize_val, width=12, bg="#3a3a3a", fg="white").grid(row=0, column=1, sticky="w", padx=5)

        # Rotate
        self.do_rotate = tk.BooleanVar()
        tk.Checkbutton(f_ops, text="Rotation :", variable=self.do_rotate, bg=bg_color, fg=fg_color, selectcolor="#444").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.rotate_val = tk.StringVar(value="-90")
        ttk.Combobox(f_ops, textvariable=self.rotate_val, values=["-90", "90", "180"], width=10).grid(row=1, column=1, sticky="w", padx=5)

        # Filter
        self.do_filter = tk.BooleanVar()
        tk.Checkbutton(f_ops, text="Appliquer filtre :", variable=self.do_filter, bg=bg_color, fg=fg_color, selectcolor="#444").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.filter_val = tk.StringVar(value="gris")
        ttk.Combobox(f_ops, textvariable=self.filter_val, width=15,
                     values=["gris", "flou", "nettete", "contraste", "luminosite", "inversion", "autocontraste"]).grid(row=2, column=1, sticky="w", padx=5)

        # ── Progression ──
        self.progress = ttk.Progressbar(self, orient="horizontal", mode="determinate")
        self.progress.pack(fill="x", padx=10, pady=15)
        
        self.status_lbl = tk.Label(self, text="Prêt", bg=bg_color, fg="#aaa")
        self.status_lbl.pack()

        # ── Boutons ──
        bottom = tk.Frame(self, bg=bg_color)
        bottom.pack(fill="x", padx=10, pady=10)
        tk.Button(bottom, text="Fermer", command=self.destroy, bg="#444", fg="white").pack(side="right", padx=5)
        tk.Button(bottom, text="Lancer le traitement", command=self._start_batch, bg="#1b5e20", fg="white", font=("Arial", 9, "bold")).pack(side="right", padx=5)

    def _pick_source(self):
        d = filedialog.askdirectory(title="Dossier source")
        if d: self.source_dir.set(d)

    def _pick_dest(self):
        d = filedialog.askdirectory(title="Dossier destination")
        if d: self.dest_dir.set(d)

    def _start_batch(self):
        src = self.source_dir.get()
        dst = self.dest_dir.get()
        if not src or not dst:
            messagebox.showerror("Erreur", "Veuillez sélectionner source et destination.")
            return

        supported = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp')
        files = [f for f in os.listdir(src) if f.lower().endswith(supported)]
        if not files:
            messagebox.showinfo("Info", "Aucune image trouvée dans la source.")
            return

        self.progress["maximum"] = len(files)
        self.progress["value"] = 0

        success_count = 0
        for i, f in enumerate(files):
            in_path = os.path.join(src, f)
            out_path = os.path.join(dst, f)
            self.status_lbl.config(text=f"Traitement : {f}")
            self.update_idletasks()

            try:
                img = Image.open(in_path)
                if img.mode == "P": img = img.convert("RGBA")
                elif img.mode not in ("RGB", "RGBA"): img = img.convert("RGB")

                # Apply ops
                if self.do_resize.get():
                    parts = self.resize_val.get().split('x')
                    img = ImageProcessor.resize_image(img, int(parts[0]), int(parts[1]))
                if self.do_rotate.get():
                    img = ImageProcessor.rotate_image(img, int(self.rotate_val.get()))
                if self.do_filter.get():
                    img = ImageProcessor.apply_filter(img, self.filter_val.get())

                img.save(out_path)
                success_count += 1
            except Exception as e:
                print(f"Erreur sur {f} : {e}")

            self.progress["value"] = i + 1

        self.status_lbl.config(text=f"Terminé : {success_count}/{len(files)} images.")
        self.app.action_logger.log_action("Traitement par lot", f"Appliqué sur {success_count} images (de {os.path.basename(src)} vers {os.path.basename(dst)})")
        messagebox.showinfo("Succès", f"Traitement terminé.\n{success_count} images sauvegardées.")
