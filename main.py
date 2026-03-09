import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import Image
import os

from src.ui.image_viewer import ImageViewer
from src.ui.left_toolbar import LeftToolbar
from src.ui.right_panel import RightPanel
from src.ui.menus import create_menus
from src.ui.batch_processor import BatchProcessorDialog

from src.core.file_manager import FileManager
from src.core.image_processor import ImageProcessor
from src.core.annotation_manager import AnnotationManager
from src.core.stats_manager import StatsManager
from src.core.llm_client import LLMClient
from src.core.action_logger import ActionLogger


class TkImageStudio:
    def __init__(self, root):
        self.root = root
        self.root.title("TkImage Studio")
        self.root.geometry("1250x800")
        self.root.configure(bg="#1e1e1e")

        # State
        self.current_image = None       # PIL Image (courante, potentiellement modifiée)
        self.original_image = None      # PIL Image (originale, pour réinitialiser)
        self.is_dark = True

        # Theme colors
        self.DARK = {
            "bg": "#1e1e1e", "fg": "#e0e0e0",
            "toolbar_bg": "#333333", "btn_bg": "#444444",
            "panel_bg": "#2d2d2d", "entry_bg": "#3a3a3a",
            "canvas_bg": "#1e1e1e", "header_bg": "#2b2b2b",
            "status_bg": "#1a1a1a", "status_fg": "#aaaaaa",
            "section_fg": "#90caf9",
        }
        self.LIGHT = {
            "bg": "#f0f0f0", "fg": "#212121",
            "toolbar_bg": "#e0e0e0", "btn_bg": "#d0d0d0",
            "panel_bg": "#f5f5f5", "entry_bg": "#ffffff",
            "canvas_bg": "#e8e8e8", "header_bg": "#f0f0f0",
            "status_bg": "#e0e0e0", "status_fg": "#333333",
            "section_fg": "#1565c0",
        }

        # Core
        self.file_manager = FileManager(self)
        self.annotation_manager = AnnotationManager()
        self.llm_client = LLMClient()
        self.action_logger = ActionLogger()
        self.action_logger.log_action("Démarrage", "Lancement de l'application TkImage Studio")

        # UI
        self.setup_ui()
        create_menus(self)
        self.setup_bindings()

    # ==================== UI Setup ====================

    def setup_ui(self):
        # ── Status bar (bottom) ──
        self.status_bar = tk.Label(
            self.root, text="Prêt — Aucune image chargée",
            bg="#1a1a1a", fg="#aaaaaa", anchor="w", padx=10,
            font=("Arial", 9), bd=1, relief="sunken"
        )
        self.status_bar.pack(side="bottom", fill="x")

        # ── Main container ──
        self.main_container = tk.Frame(self.root, bg="#1e1e1e")
        self.main_container.pack(fill="both", expand=True)

        # ── Left toolbar ──
        self.left_toolbar = LeftToolbar(self.main_container, self)
        self.left_toolbar.pack(side="left", fill="y")

        # ── Right panel ──
        self.right_panel = RightPanel(self.main_container, self)
        self.right_panel.pack(side="right", fill="y")

        # ── Center: image viewer ──
        self.viewer = ImageViewer(self.main_container)
        self.viewer.pack(side="left", fill="both", expand=True)

    def setup_bindings(self):
        self.root.bind("<Control-o>", lambda e: self.open_image())
        self.root.bind("<Control-d>", lambda e: self.open_folder())
        self.root.bind("<Control-s>", lambda e: self.save_image())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
        self.root.bind("<Control-z>", lambda e: self.reset_image())
        self.root.bind("<Left>", lambda e: self.prev_image())
        self.root.bind("<Right>", lambda e: self.next_image())
        self.root.bind("<plus>", lambda e: self.zoom_in())
        self.root.bind("<minus>", lambda e: self.zoom_out())

    # ==================== Theme ====================

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        t = self.DARK if self.is_dark else self.LIGHT

        # Root & main container
        self.root.configure(bg=t["bg"])
        self.main_container.configure(bg=t["bg"])

        # Status bar
        self.status_bar.configure(bg=t["status_bg"], fg=t["status_fg"])

        # Viewer
        self.viewer.configure(bg=t["header_bg"])
        self.viewer.header.configure(bg=t["header_bg"], fg=t["fg"])
        self.viewer.canvas.configure(bg=t["canvas_bg"])

        # Left toolbar
        self.left_toolbar.configure(bg=t["toolbar_bg"])
        for widget in self.left_toolbar.winfo_children():
            if isinstance(widget, tk.Label):
                widget.configure(bg=t["toolbar_bg"], fg=t["section_fg"])
            elif isinstance(widget, tk.Button):
                if widget.cget("bg") == "#8b0000":
                    widget.configure(fg="white")
                else:
                    widget.configure(bg=t["btn_bg"], fg=t["fg"])
            elif isinstance(widget, tk.Frame):
                widget.configure(bg=t["toolbar_bg"])
                for child in widget.winfo_children():
                    if isinstance(child, tk.Button):
                        child.configure(bg=t["btn_bg"], fg=t["fg"])

        # Right panel
        self.right_panel.configure(bg=t["panel_bg"])
        for tab_frame in [self.right_panel.ann_frame, self.right_panel.stats_frame, self.right_panel.ia_frame]:
            tab_frame.configure(bg=t["panel_bg"])
            for widget in tab_frame.winfo_children():
                try:
                    if isinstance(widget, tk.Label):
                        widget.configure(bg=t["panel_bg"], fg=t["fg"])
                    elif isinstance(widget, tk.Text):
                        widget.configure(bg=t["entry_bg"], fg=t["fg"])
                    elif isinstance(widget, tk.Entry):
                        widget.configure(bg=t["entry_bg"], fg=t["fg"])
                    elif isinstance(widget, tk.Frame):
                        widget.configure(bg=t["panel_bg"])
                        for child in widget.winfo_children():
                            if isinstance(child, tk.Radiobutton):
                                child.configure(bg=t["panel_bg"], fg=t["fg"], selectcolor=t["btn_bg"])
                            elif isinstance(child, tk.Button):
                                child.configure(fg="white")
                except tk.TclError:
                    pass

        label = "Mode clair" if self.is_dark else "Mode sombre"
        self.set_status(f"Thème basculé : {label}")

    # ==================== Image Loading ====================

    def load_image(self, path):
        """Charge et affiche une image depuis un chemin."""
        try:
            img = Image.open(path)
            if img.mode == "P":
                img = img.convert("RGBA")
            elif img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGB")

            self.current_image = img.copy()
            self.original_image = img.copy()

            label = self.file_manager.get_position_label()
            filename = os.path.basename(path)
            self.viewer.set_image(self.current_image, f"{label}  —  {filename}")

            self.set_status(f"Image chargée : {filename}  |  {img.width}x{img.height}  |  {img.mode}")

            # Update right panel
            self.right_panel.load_annotation(path)
            self._refresh_stats()
            self.action_logger.log_action("Fichier", f"Ouverture de l'image : {filename}")
        except Exception as e:
            self.set_status(f"Erreur : {e}")

    def _refresh_display(self):
        """Met à jour l'affichage après un traitement."""
        if self.current_image:
            label = self.file_manager.get_position_label()
            name = os.path.basename(self.file_manager.current_path or "")
            self.viewer.set_image(self.current_image, f"{label}  —  {name}")

    def _refresh_stats(self):
        stats = StatsManager.compute_stats(
            self.current_image,
            self.file_manager.current_path,
            self.file_manager.image_list,
            self.annotation_manager
        )
        self.right_panel.update_stats(stats)

    # ==================== File Operations ====================

    def open_image(self):
        self.file_manager.open_image()

    def open_folder(self):
        self.file_manager.open_folder()

    def save_image(self):
        self.file_manager.save_image()

    def save_as(self):
        self.file_manager.save_as()

    def export_json(self):
        self.file_manager.export_annotations_json()

    def export_csv(self):
        self.file_manager.export_annotations_csv()

    # ==================== Navigation ====================

    def next_image(self):
        self.file_manager.next_image()

    def prev_image(self):
        self.file_manager.prev_image()

    # ==================== Zoom ====================

    def zoom_in(self):
        self.viewer.zoom_in()

    def zoom_out(self):
        self.viewer.zoom_out()

    def zoom_fit(self):
        self.viewer.zoom_fit()

    # ==================== Image Processing ====================

    def apply_filter(self, name):
        if not self.current_image:
            self.set_status("Aucune image à traiter.")
            return
        self.current_image = ImageProcessor.apply_filter(self.current_image, name)
        self._refresh_display()
        self.set_status(f"Filtre appliqué : {name}")
        self.action_logger.log_action("Traitement", f"Application du filtre : {name}")

    def rotate_90(self):
        if not self.current_image:
            return
        self.current_image = ImageProcessor.rotate_image(self.current_image, -90)
        self._refresh_display()
        self.set_status("Image pivotée de 90°")
        self.action_logger.log_action("Traitement", "Rotation de l'image de 90°")

    def resize_dialog(self):
        if not self.current_image:
            return
        w, h = self.current_image.size
        new_size = simpledialog.askstring(
            "Redimensionner",
            f"Taille actuelle : {w}x{h}\n\nNouvelle taille (largeur x hauteur) :",
            initialvalue=f"{w}x{h}"
        )
        if not new_size or "x" not in new_size:
            return
        try:
            nw, nh = map(int, new_size.split("x"))
            self.current_image = ImageProcessor.resize_image(self.current_image, nw, nh)
            self._refresh_display()
            self.set_status(f"Image redimensionnée : {nw}x{nh}")
            self.action_logger.log_action("Traitement", f"Redimensionnement : {nw}x{nh}")
        except ValueError:
            self.set_status("Format invalide. Utilisez : largeurxhauteur")

    def crop_dialog(self):
        if not self.current_image:
            return
        w, h = self.current_image.size
        box_str = simpledialog.askstring(
            "Recadrer",
            f"Taille actuelle : {w}x{h}\n\n"
            "Boîte de recadrage (gauche, haut, droite, bas) :",
            initialvalue=f"0, 0, {w}, {h}"
        )
        if not box_str:
            return
        try:
            parts = [int(x.strip()) for x in box_str.split(",")]
            if len(parts) != 4:
                raise ValueError
            self.current_image = ImageProcessor.crop_image(self.current_image, tuple(parts))
            self._refresh_display()
            self.set_status(f"Image recadrée : {parts}")
            self.action_logger.log_action("Traitement", f"Recadrage (box: {parts})")
        except ValueError:
            self.set_status("Format invalide. Utilisez : gauche, haut, droite, bas")

    def reset_image(self):
        if self.original_image:
            self.current_image = self.original_image.copy()
            self._refresh_display()
            self.set_status("Image réinitialisée à l'original.")
            self.action_logger.log_action("Édition", "Image réinitialisée")

    def remove_from_session(self):
        """Supprime l'image courante de la session."""
        if not self.file_manager.image_list:
            return
        idx = self.file_manager.current_index
        path = self.file_manager.image_list.pop(idx)
        self.annotation_manager.delete_annotation(path)

        if self.file_manager.image_list:
            self.file_manager.current_index = min(idx, len(self.file_manager.image_list) - 1)
            new_path = self.file_manager.image_list[self.file_manager.current_index]
            self.file_manager.current_path = new_path
            self.load_image(new_path)
        else:
            self.current_image = None
            self.original_image = None
            self.viewer.clear()
            self.set_status("Session vidée.")

    def generate_session_report(self):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            title="Enregistrer le rapport de session",
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("Texte", "*.txt"), ("Tous", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.action_logger.generate_report_text())
            self.action_logger.log_action("Export", f"Rapport de session enregistré : {os.path.basename(path)}")
            self.set_status(f"Rapport de session généré : {os.path.basename(path)}")
        except Exception as e:
            self.set_status(f"Erreur d'export : {e}")

    def open_batch_processor(self):
        """Ouvre la boîte de dialogue du traitement par lot."""
        BatchProcessorDialog(self)

    # ==================== Status ====================

    def set_status(self, text):
        self.status_bar.config(text=text)


if __name__ == "__main__":
    root = tk.Tk()
    app = TkImageStudio(root)
    root.mainloop()
