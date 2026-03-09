import tkinter as tk
from tkinter import colorchooser, messagebox


def create_menus(app):
    """Crée la barre de menus complète de TkImage Studio."""
    menubar = tk.Menu(app.root)
    app.root.config(menu=menubar)

    # ── Fichier ──
    fichier = tk.Menu(menubar, tearoff=0)
    fichier.add_command(label="Ouvrir image", command=app.open_image, accelerator="Ctrl+O")
    fichier.add_command(label="Ouvrir dossier", command=app.open_folder, accelerator="Ctrl+D")
    fichier.add_separator()
    fichier.add_command(label="Enregistrer", command=app.save_image, accelerator="Ctrl+S")
    fichier.add_command(label="Enregistrer sous", command=app.save_as)
    fichier.add_separator()
    fichier.add_command(label="Exporter annotations (JSON)", command=app.export_json)
    fichier.add_command(label="Exporter annotations (CSV)", command=app.export_csv)
    fichier.add_separator()
    fichier.add_command(label="Générer rapport de session", command=app.generate_session_report)
    fichier.add_separator()
    fichier.add_command(label="Quitter", command=app.root.quit, accelerator="Ctrl+Q")
    menubar.add_cascade(label="Fichier", menu=fichier)

    # ── Édition ──
    edition = tk.Menu(menubar, tearoff=0)
    edition.add_command(label="Annuler (Réinitialiser)", command=app.reset_image, accelerator="Ctrl+Z")
    edition.add_command(label="Supprimer de la session", command=app.remove_from_session)
    menubar.add_cascade(label="Édition", menu=edition)

    # ── Filtres ──
    filtres = tk.Menu(menubar, tearoff=0)
    filtres.add_command(label="Niveaux de gris", command=lambda: app.apply_filter("gris"))
    filtres.add_command(label="Flou", command=lambda: app.apply_filter("flou"))
    filtres.add_command(label="Netteté", command=lambda: app.apply_filter("nettete"))
    filtres.add_separator()
    filtres.add_command(label="Contraste (+)", command=lambda: app.apply_filter("contraste"))
    filtres.add_command(label="Luminosité (+)", command=lambda: app.apply_filter("luminosite"))
    filtres.add_separator()
    filtres.add_command(label="Inversion", command=lambda: app.apply_filter("inversion"))
    filtres.add_command(label="Autocontraste", command=lambda: app.apply_filter("autocontraste"))
    menubar.add_cascade(label="Filtres", menu=filtres)

    # ── Outils ──
    outils = tk.Menu(menubar, tearoff=0)
    outils.add_command(label="Redimensionner", command=app.resize_dialog)
    outils.add_command(label="Recadrer", command=app.crop_dialog)
    outils.add_command(label="Pivoter 90°", command=app.rotate_90)
    outils.add_separator()
    outils.add_command(label="Traitement par lot...", command=app.open_batch_processor)
    outils.add_separator()
    outils.add_command(label="Thème sombre/clair", command=app.toggle_theme)
    outils.add_command(label="Sélecteur de couleurs", command=lambda: colorchooser.askcolor())
    menubar.add_cascade(label="Outils", menu=outils)

    # ── À propos ──
    aide = tk.Menu(menubar, tearoff=0)
    aide.add_command(label="À propos", command=lambda: messagebox.showinfo(
        "À propos",
        "TkImage Studio v1.0\n\n"
        "Application de traitement d'images\n"
        "avec Tkinter et Pillow.\n\n"
        "Taha El Younsi\n"
        "Module : Prototypage Digital\n"
        "Pr. Brahim BAKKAS"
    ))
    menubar.add_cascade(label="À propos", menu=aide)
