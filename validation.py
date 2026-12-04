"""Couche DONNÉES – nettoyage et validation des lignes lues dans les CSV.

Règle : aucune lecture de fichier, aucun accès à la base ici.
Chaque fonction reçoit des chaînes de caractères brutes et retourne une valeur propre,
ou lève ErreurValidation avec un message compréhensible par le gérant.
"""
from datetime import datetime
import math
import config


class ErreurValidation(Exception):
    """Levée quand une donnée ne respecte pas les règles de gestion."""


def nettoyer_texte(valeur):
    """Retourne la chaîne sans espaces superflus. None devient "" (chaîne vide)."""
    if valeur is None:
        return ""
    return str(valeur).strip()


def convertir_prix(valeur):
    """Convertit un prix texte en float arrondi au centime (RG2)."""
    texte = nettoyer_texte(valeur).replace(",", ".")
    if not texte:
        raise ErreurValidation("prix manquant")
    try:
        prix = float(texte)
    except ValueError as err:
        raise ErreurValidation(f"prix invalide : '{valeur}'") from err
    if not math.isfinite(prix) or prix <= 0:
        raise ErreurValidation(f"prix doit être strictement positif : '{valeur}'")
    return round(prix, 2)


def convertir_entier(valeur, champ, defaut=None, minimum=0):
    """Convertit un texte en entier >= minimum."""
    texte = nettoyer_texte(valeur)
    if not texte:
        if defaut is not None:
            return defaut
        raise ErreurValidation(f"{champ} manquant")
    try:
        nombre = int(texte)
    except ValueError as err:
        raise ErreurValidation(f"{champ} invalide : '{valeur}'") from err
    if nombre < minimum:
        raise ErreurValidation(f"{champ} doit être >= {minimum} : '{valeur}'")
    return nombre


def normaliser_categorie(valeur):
    """Retourne la forme officielle de la catégorie grâce à config.CATEGORIES."""
    texte = nettoyer_texte(valeur).casefold()
    if not texte:
        raise ErreurValidation("catégorie manquante")
    if texte not in config.CATEGORIES:
        raise ErreurValidation(f"catégorie inconnue : '{valeur}'")
    return config.CATEGORIES[texte]


def valider_produit(ligne):
    """Transforme une ligne brute de produits.csv en NOUVEAU dictionnaire propre et typé."""
    if ligne is None:
        raise ErreurValidation("ligne vide")

    reference = nettoyer_texte(ligne.get("reference")).upper()
    if not reference:
        raise ErreurValidation("référence manquante")

    nom = nettoyer_texte(ligne.get("nom"))
    if not nom:
        raise ErreurValidation("nom manquant")

    categorie = normaliser_categorie(ligne.get("categorie"))
    prix = convertir_prix(ligne.get("prix"))
    quantite = convertir_entier(ligne.get("quantite"), "quantite", defaut=None, minimum=0)
    seuil_alerte = convertir_entier(
        ligne.get("seuil_alerte"),
        "seuil_alerte",
        defaut=config.SEUIL_ALERTE_DEFAUT,
        minimum=0,
    )
    fournisseur = nettoyer_texte(ligne.get("fournisseur")) or config.FOURNISSEUR_DEFAUT

    return {
        "reference": reference,
        "nom": nom,
        "categorie": categorie,
        "prix": prix,
        "quantite": quantite,
        "seuil_alerte": seuil_alerte,
        "fournisseur": fournisseur,
    }


def valider_date(valeur):
    """BONUS – Vérifie le format AAAA-MM-JJ (datetime.strptime). Retourne la date (str)."""
    texte = nettoyer_texte(valeur)
    if not texte:
        raise ErreurValidation("date manquante")
    try:
        datetime.strptime(texte, "%Y-%m-%d")
    except ValueError as err:
        raise ErreurValidation(f"date invalide (attendu AAAA-MM-JJ) : '{valeur}'") from err
    return texte


def valider_vente(ligne):
    """BONUS – Valide une ligne de ventes.csv -> {"date", "reference", "quantite" (int >= 1)}."""
    if ligne is None:
        raise ErreurValidation("ligne vide")
    date_vente = valider_date(ligne.get("date"))
    reference = nettoyer_texte(ligne.get("reference")).upper()
    if not reference:
        raise ErreurValidation("référence manquante")
    quantite = convertir_entier(ligne.get("quantite"), "quantite", defaut=None, minimum=1)
    return {
        "date": date_vente,
        "reference": reference,
        "quantite": quantite,
    }
