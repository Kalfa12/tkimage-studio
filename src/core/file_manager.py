import os
import json
from tkinter import filedialog

SUPPORTED_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif', '.webp')


class FileManager:
    """Gestion des fichiers images : ouverture, dossier, sauvegarde, export."""

    def __init__(self, app):
        self.app = app
        self.current_path = None
        self.image_list = []
        self.current_index = 0

    # ── Ouvrir une seule image ──
    def open_image(self):
        path = filedialog.askopenfilename(
            title="Ouvrir une image",
            filetypes=[
                ("Images", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif *.webp"),
                ("Tous", "*.*")
            ]
        )
        if not path:
            return
        self.image_list = [path]
        self.current_index = 0
        self.current_path = path
        self.app.load_image(path)

    # ── Ouvrir un dossier ──
    def open_folder(self):
        folder = filedialog.askdirectory(title="Ouvrir un dossier d'images")
        if not folder:
            return
        files = sorted([
            os.path.join(folder, f) for f in os.listdir(folder)
            if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS
        ])
        if not files:
            self.app.set_status("Aucune image trouvée dans ce dossier.")
            return
        self.image_list = files
        self.current_index = 0
        self.current_path = files[0]
        self.app.load_image(files[0])

    # ── Navigation ──
    def next_image(self):
        if not self.image_list:
            return
        self.current_index = (self.current_index + 1) % len(self.image_list)
        self.current_path = self.image_list[self.current_index]
        self.app.load_image(self.current_path)

    def prev_image(self):
        if not self.image_list:
            return
        self.current_index = (self.current_index - 1) % len(self.image_list)
        self.current_path = self.image_list[self.current_index]
        self.app.load_image(self.current_path)

    # ── Sauvegarde ──
    def save_image(self):
        if not self.current_path or not self.app.current_image:
            return
        self.app.current_image.save(self.current_path)
        self.app.set_status(f"Image enregistrée : {os.path.basename(self.current_path)}")

    def save_as(self):
        if not self.app.current_image:
            return
        path = filedialog.asksaveasfilename(
            title="Enregistrer sous",
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"), ("JPEG", "*.jpg *.jpeg"),
                ("BMP", "*.bmp"), ("Tous", "*.*")
            ]
        )
        if not path:
            return
        self.app.current_image.save(path)
        self.current_path = path
        self.app.set_status(f"Image enregistrée : {os.path.basename(path)}")

    # ── Export annotations ──
    def export_annotations_json(self):
        data = self.app.annotation_manager.get_all()
        if not data:
            self.app.set_status("Aucune annotation à exporter.")
            return
        path = filedialog.asksaveasfilename(
            title="Exporter annotations (JSON)",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")]
        )
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.app.set_status(f"Annotations exportées : {os.path.basename(path)}")

    def export_annotations_csv(self):
        import csv
        data = self.app.annotation_manager.get_all()
        if not data:
            self.app.set_status("Aucune annotation à exporter.")
            return
        path = filedialog.asksaveasfilename(
            title="Exporter annotations (CSV)",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")]
        )
        if path:
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Fichier", "Description", "Note", "Classe", "Tags"])
                for filepath, ann in data.items():
                    writer.writerow([
                        os.path.basename(filepath),
                        ann.get("description", ""),
                        ann.get("note", ""),
                        ann.get("classe", ""),
                        ann.get("tags", "")
                    ])
            self.app.set_status(f"Annotations CSV exportées : {os.path.basename(path)}")

    def get_position_label(self):
        if not self.image_list:
            return "Aucune image"
        return f"Image {self.current_index + 1} / {len(self.image_list)}"
