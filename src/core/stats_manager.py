import os


class StatsManager:
    """Calcul de statistiques sur les images et annotations."""

    @staticmethod
    def compute_stats(current_image, current_path, image_list, annotations):
        stats = {}

        # Infos image courante
        if current_image:
            stats["dimensions"] = f"{current_image.width} x {current_image.height} px"
            stats["mode"] = current_image.mode
        else:
            stats["dimensions"] = "—"
            stats["mode"] = "—"

        if current_path and os.path.exists(current_path):
            size_bytes = os.path.getsize(current_path)
            if size_bytes < 1024:
                stats["poids"] = f"{size_bytes} octets"
            elif size_bytes < 1024 * 1024:
                stats["poids"] = f"{size_bytes / 1024:.1f} Ko"
            else:
                stats["poids"] = f"{size_bytes / (1024 * 1024):.1f} Mo"
        else:
            stats["poids"] = "—"

        # Infos collection
        stats["nombre_images"] = len(image_list)

        # Annotations
        all_ann = annotations.get_all()
        notes = [a["note"] for a in all_ann.values() if a.get("note", 0) > 0]
        stats["moyenne_notes"] = f"{sum(notes) / len(notes):.1f}" if notes else "—"

        # Comptage par classe
        classes = {}
        for a in all_ann.values():
            cls = a.get("classe", "").strip()
            if cls:
                classes[cls] = classes.get(cls, 0) + 1
        stats["par_classe"] = classes if classes else {"—": 0}

        return stats
