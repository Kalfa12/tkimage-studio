import tkinter as tk
from tkinter import ttk
import threading


class RightPanel(tk.Frame):
    """Panneau droit avec 3 onglets : Annotation, Statistiques, IA."""

    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, bg="#2d2d2d", width=280, **kwargs)
        self.app = app
        self.pack_propagate(False)

        # Notebook (tabs)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=3, pady=3)

        # Style
        style = ttk.Style()
        style.configure("TNotebook", background="#2d2d2d")
        style.configure("TNotebook.Tab", padding=[10, 4])

        # ── Tab 1 : Annotation ──
        self.ann_frame = tk.Frame(self.notebook, bg="#2d2d2d")
        self.notebook.add(self.ann_frame, text="Annotations")
        self._build_annotation_tab()

        # ── Tab 2 : Stats ──
        self.stats_frame = tk.Frame(self.notebook, bg="#2d2d2d")
        self.notebook.add(self.stats_frame, text="Statistiques")
        self._build_stats_tab()

        # ── Tab 3 : IA ──
        self.ia_frame = tk.Frame(self.notebook, bg="#2d2d2d")
        self.notebook.add(self.ia_frame, text="IA")
        self._build_ia_tab()

    # ============================
    # TAB 1 : Annotations
    # ============================
    def _build_annotation_tab(self):
        f = self.ann_frame

        # Description
        tk.Label(f, text="Description :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(10, 2))
        self.desc_entry = tk.Text(f, height=3, bg="#3a3a3a", fg="white",
                                  relief="flat", font=("Arial", 10), wrap="word")
        self.desc_entry.pack(fill="x", padx=10, pady=2)

        # Note
        tk.Label(f, text="Note (1-5) :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.note_var = tk.IntVar(value=0)
        note_frame = tk.Frame(f, bg="#2d2d2d")
        note_frame.pack(fill="x", padx=10, pady=2)
        for i in range(1, 6):
            tk.Radiobutton(note_frame, text=str(i), variable=self.note_var, value=i,
                           bg="#2d2d2d", fg="white", selectcolor="#555555",
                           font=("Arial", 10)).pack(side="left", padx=4)

        # Classe
        tk.Label(f, text="Classe :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.class_var = tk.StringVar()
        self.class_combo = ttk.Combobox(f, textvariable=self.class_var, width=20,
                                         values=["Paysage", "Portrait", "Nature", "Urbain",
                                                 "Architecture", "Autre"])
        self.class_combo.pack(fill="x", padx=10, pady=2)

        # Tags
        tk.Label(f, text="Tags (séparés par virgule) :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.tags_entry = tk.Entry(f, bg="#3a3a3a", fg="white", relief="flat",
                                   font=("Arial", 10))
        self.tags_entry.pack(fill="x", padx=10, pady=2)

        # Bouton sauvegarder
        tk.Button(f, text="Sauvegarder l'annotation", command=self._save_annotation,
                  bg="#1b5e20", fg="white", relief="flat", font=("Arial", 10),
                  pady=5).pack(fill="x", padx=10, pady=(15, 5))

        # Bouton export
        export_frame = tk.Frame(f, bg="#2d2d2d")
        export_frame.pack(fill="x", padx=10, pady=5)
        tk.Button(export_frame, text="Export JSON", command=self.app.export_json,
                  bg="#0d47a1", fg="white", relief="flat", font=("Arial", 9),
                  width=12).pack(side="left", padx=2)
        tk.Button(export_frame, text="Export CSV", command=self.app.export_csv,
                  bg="#0d47a1", fg="white", relief="flat", font=("Arial", 9),
                  width=12).pack(side="right", padx=2)

    def _save_annotation(self):
        path = self.app.file_manager.current_path
        if not path:
            self.app.set_status("Aucune image sélectionnée.")
            return
        desc = self.desc_entry.get("1.0", tk.END).strip()
        note = self.note_var.get()
        classe = self.class_var.get()
        tags = self.tags_entry.get().strip()
        self.app.annotation_manager.save_annotation(path, desc, note, classe, tags)
        self.app.set_status(f"Annotation sauvegardée pour : {path.split('/')[-1]}")

    def load_annotation(self, filepath):
        """Charge l'annotation d'une image dans les champs."""
        ann = self.app.annotation_manager.get_annotation(filepath)
        self.desc_entry.delete("1.0", tk.END)
        self.desc_entry.insert("1.0", ann.get("description", ""))
        self.note_var.set(ann.get("note", 0))
        self.class_var.set(ann.get("classe", ""))
        self.tags_entry.delete(0, tk.END)
        self.tags_entry.insert(0, ann.get("tags", ""))

    # ============================
    # TAB 2 : Statistiques
    # ============================
    def _build_stats_tab(self):
        f = self.stats_frame
        self.stats_text = tk.Text(f, bg="#2d2d2d", fg="#e0e0e0", relief="flat",
                                   font=("Courier", 10), wrap="word", state="disabled")
        self.stats_text.pack(fill="both", expand=True, padx=10, pady=10)

    def update_stats(self, stats):
        self.stats_text.config(state="normal")
        self.stats_text.delete("1.0", tk.END)

        lines = [
            "══ Image courante ══",
            f"  Dimensions : {stats.get('dimensions', '—')}",
            f"  Mode       : {stats.get('mode', '—')}",
            f"  Poids      : {stats.get('poids', '—')}",
            "",
            "══ Collection ══",
            f"  Nombre d'images : {stats.get('nombre_images', 0)}",
            f"  Moyenne notes   : {stats.get('moyenne_notes', '—')}",
            "",
            "══ Par classe ══",
        ]
        par_classe = stats.get("par_classe", {})
        for cls, count in par_classe.items():
            lines.append(f"  {cls} : {count}")

        self.stats_text.insert("1.0", "\n".join(lines))
        self.stats_text.config(state="disabled")

    # ============================
    # TAB 3 : IA
    # ============================
    def _build_ia_tab(self):
        f = self.ia_frame

        # Tâche
        tk.Label(f, text="Tâche :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(10, 2))
        self.task_var = tk.StringVar(value="Décrire l'image")
        task_combo = ttk.Combobox(f, textvariable=self.task_var, width=25,
                                   values=[
                                       "Décrire l'image",
                                       "Suggérer des transformations",
                                       "Proposer une classification",
                                       "Générer du code de traitement",
                                       "Proposition libre"
                                   ])
        task_combo.pack(fill="x", padx=10, pady=2)

        # Prompt
        tk.Label(f, text="Prompt :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.prompt_text = tk.Text(f, height=4, bg="#3a3a3a", fg="white",
                                    relief="flat", font=("Arial", 10), wrap="word")
        self.prompt_text.pack(fill="x", padx=10, pady=2)

        # Bouton Générer
        tk.Button(f, text="Générer", command=self._generate,
                  bg="#e65100", fg="white", relief="flat", font=("Arial", 10, "bold"),
                  pady=5).pack(fill="x", padx=10, pady=(10, 5))

        # Réponse
        tk.Label(f, text="Réponse IA :", bg="#2d2d2d", fg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.response_text = tk.Text(f, bg="#1a1a2e", fg="#e0e0e0", relief="flat",
                                      font=("Courier", 9), wrap="word")
        self.response_text.pack(fill="both", expand=True, padx=10, pady=2)

        # Bouton copier
        tk.Button(f, text="Copier le code", command=self._copy_response,
                  bg="#444444", fg="white", relief="flat", font=("Arial", 9)).pack(
            fill="x", padx=10, pady=(5, 10))

    def _generate(self):
        task = self.task_var.get()
        user_prompt = self.prompt_text.get("1.0", tk.END).strip()

        # Determine if we should send the image (vision tasks)
        vision_tasks = ["Décrire l'image", "Suggérer des transformations", "Proposer une classification"]
        send_image = task in vision_tasks and self.app.current_image is not None

        # Map UI task to highly optimized English prompts for the LLM
        task_prompts = {
            "Décrire l'image": "Analyze the provided image in detail. Describe its main subjects, colors, lighting, composition, and any notable objects or text.",
            "Suggérer des transformations": "Based on the visual qualities of this image (brightness, contrast, color balance, blur), suggest specific image processing operations (e.g., cropping, contrast enhancement, specific filters) that would improve or creatively alter it.",
            "Proposer une classification": "Categorize this image into one or more relevant photography/art classes (e.g., Portrait, Landscape, Architecture, Macro, Abstract). Justify your classification based on visual evidence.",
            "Générer du code de traitement": "Write Python code using the Pillow (PIL) library to process images based on the user's instructions. Provide ONLY valid Python code.",
            "Proposition libre": "Answer the user's specific request regarding image processing or the provided image."
        }
        
        base_instruction = task_prompts.get(task, task)

        # Build prompt
        prompt = f"Task Instruction: {base_instruction}\n\n"
        if self.app.current_image:
            w, h = self.app.current_image.size
            prompt += f"Image Details:\n- Dimensions: {w}x{h} pixels\n- Color Mode: {self.app.current_image.mode}\n\n"
        if user_prompt:
            prompt += f"User Additional Instructions: {user_prompt}\n\n"
            
        prompt += "CRITICAL: You MUST write your final response entirely in French."

        # Get a copy of the image for the thread (if vision task)
        pil_image = self.app.current_image.copy() if send_image else None

        self.response_text.delete("1.0", tk.END)
        self.response_text.insert("1.0", "Génération en cours...")
        self.app.set_status("IA : génération en cours...")

        threading.Thread(target=self._fetch, args=(prompt, pil_image), daemon=True).start()

    def _fetch(self, prompt, pil_image=None):
        try:
            result = self.app.llm_client.generate_response(prompt, pil_image=pil_image)
            self.app.root.after(0, self._on_success, result)
        except Exception as e:
            self.app.root.after(0, self._on_error, str(e))

    def _on_success(self, result):
        self.response_text.delete("1.0", tk.END)
        self.response_text.insert("1.0", result)
        self.app.set_status("IA : réponse reçue.")

    def _on_error(self, error):
        self.response_text.delete("1.0", tk.END)
        self.response_text.insert("1.0", f"Erreur : {error}")
        self.app.set_status(f"IA : erreur — {error[:60]}")

    def _copy_response(self):
        text = self.response_text.get("1.0", tk.END).strip()
        if text:
            self.app.root.clipboard_clear()
            self.app.root.clipboard_append(text)
            self.app.set_status("Code copié dans le presse-papier.")
