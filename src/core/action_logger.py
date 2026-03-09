import datetime
import os

class ActionLogger:
    """Enregistre toutes les actions de la session pour la traçabilité."""

    def __init__(self):
        self.actions = []
        
    def log_action(self, action_type, details):
        """Enregistre une action avec l'horodatage."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.actions.append({
            "time": timestamp,
            "type": action_type,
            "details": details
        })

    def generate_report_text(self):
        """Génère le texte du rapport de session (Markdown/Texte)."""
        lines = [
            "# Rapport de Session : TkImage Studio",
            f"Date du rapport : {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## Historique des opérations",
            ""
        ]
        
        if not self.actions:
            lines.append("*Aucune action enregistrée durant cette session.*")
        else:
            for i, act in enumerate(self.actions, 1):
                lines.append(f"**{i}. [{act['time']}] {act['type']}**")
                lines.append(f"   > {act['details']}")
                lines.append("")
                
        return "\n".join(lines)
