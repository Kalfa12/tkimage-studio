import json
import os


class AnnotationManager:
    """Gestion des annotations : description, note, classe, tags par image."""

    def __init__(self):
        self.annotations = {}  # {filepath: {description, note, classe, tags}}

    def save_annotation(self, filepath, description="", note=0, classe="", tags=""):
        self.annotations[filepath] = {
            "description": description,
            "note": note,
            "classe": classe,
            "tags": tags,
        }

    def get_annotation(self, filepath):
        return self.annotations.get(filepath, {
            "description": "",
            "note": 0,
            "classe": "",
            "tags": "",
        })

    def get_all(self):
        return self.annotations

    def delete_annotation(self, filepath):
        if filepath in self.annotations:
            del self.annotations[filepath]

    def load_from_json(self, json_path):
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                self.annotations = json.load(f)

    def save_to_json(self, json_path):
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.annotations, f, ensure_ascii=False, indent=2)
