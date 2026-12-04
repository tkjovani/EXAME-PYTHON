
"""Couche DONNÉES – lecture et écriture de fichiers CSV.

Règle : ce module ne connaît AUCUNE règle métier.
Il lit et écrit, c'est tout.
"""

import csv
from pathlib import Path
import config


def lire_csv(chemin):
    """Lit un fichier CSV et retourne une liste de dictionnaires."""

    chemin = Path(chemin)

    if not chemin.exists():
        raise FileNotFoundError(
            f"Le fichier CSV est introuvable : {chemin}"
        )

    with open(chemin, mode="r", encoding="utf-8", newline="") as fichier:
        lecteur = csv.DictReader(
            fichier,
            delimiter=config.SEPARATEUR
        )

        return list(lecteur)


def ecrire_csv(chemin, lignes, colonnes):
    """Écrit une liste de dictionnaires dans un fichier CSV."""

    chemin = Path(chemin)

    # Créer le dossier parent s'il n'existe pas
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with open(chemin, mode="w", encoding="utf-8", newline="") as fichier:
        redacteur = csv.DictWriter(
            fichier,
            fieldnames=colonnes,
            delimiter=config.SEPARATEUR,
            extrasaction="ignore"
        )

        redacteur.writeheader()
        redacteur.writerows(lignes)
