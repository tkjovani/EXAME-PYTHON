"""Couche MÉTIER – règles de gestion RG1 à RG10 de la boutique TechStock."""
from datetime import date
import sqlite3

import config
import csv_service
import database
from validation import (
    ErreurValidation,
    convertir_prix,
    nettoyer_texte,
    valider_produit,
    valider_vente,
)


class ErreurMetier(Exception):
    """Levée quand une opération viole une règle de gestion."""


def lire_csv_verifie(chemin, colonnes):
    """Lit un CSV (csv_service.lire_csv) et vérifie la présence des colonnes attendues."""
    lignes = csv_service.lire_csv(chemin)
    if not lignes:
        # Vérifier quand même l'en-tête si le fichier ne contient que la ligne d'en-tête
        with open(chemin, mode="r", encoding="utf-8", newline="") as f:
            premiere_ligne = f.readline().strip()
        entetes = [c.strip() for c in premiere_ligne.split(config.SEPARATEUR)] if premiere_ligne else []
    else:
        entetes = list(lignes[0].keys())

    manquantes = [col for col in colonnes if col not in entetes]
    if manquantes:
        raise ErreurMetier(
            f"Colonnes manquantes dans {chemin} : {', '.join(manquantes)}"
        )
    return lignes


def _formater_rejet(numero_ligne, ligne_brute, colonnes, message_erreur):
    """Construit un dictionnaire de rejet homogène pour l'export CSV."""
    rejet = {"ligne": numero_ligne}
    for col in colonnes:
        rejet[col] = "" if ligne_brute is None or ligne_brute.get(col) is None else ligne_brute.get(col)
    rejet["erreur"] = message_erreur
    return rejet


def importer_produits(connexion, chemin=config.CSV_PRODUITS):
    """Importe produits.csv dans la base (RG1, RG8). Retourne (nombre_importes, rejets)."""
    lignes = lire_csv_verifie(chemin, config.COLONNES_PRODUITS)
    references_vues = set()
    rejets = []
    nb_importes = 0

    for idx, ligne in enumerate(lignes, start=2):
        # Détection d'une ligne incomplète (moins de colonnes que prévu -> valeur None)
        if None in ligne or any(ligne.get(col) is None for col in config.COLONNES_PRODUITS):
            rejets.append(
                _formater_rejet(idx, ligne, config.COLONNES_PRODUITS, "ligne incomplète")
            )
            continue

        try:
            produit = valider_produit(ligne)
            ref = produit["reference"]
            if ref in references_vues:
                raise ErreurValidation(f"référence en doublon : '{ref}'")
            references_vues.add(ref)
            database.inserer_produit(connexion, produit)
            nb_importes += 1
        except ErreurValidation as err:
            rejets.append(
                _formater_rejet(idx, ligne, config.COLONNES_PRODUITS, str(err))
            )

    connexion.commit()

    colonnes_rejets = ["ligne"] + config.COLONNES_PRODUITS + ["erreur"]
    csv_service.ecrire_csv(config.EXPORT_DIR / "rejets_produits.csv", rejets, colonnes_rejets)
    return nb_importes, rejets


def importer_ventes(connexion, chemin=config.CSV_VENTES):
    """BONUS – Importe l'historique des ventes (RG8, RG9 : le stock n'est PAS modifié)."""
    lignes = lire_csv_verifie(chemin, config.COLONNES_VENTES)
    rejets = []
    nb_importees = 0

    for idx, ligne in enumerate(lignes, start=2):
        if None in ligne or any(ligne.get(col) is None for col in config.COLONNES_VENTES):
            rejets.append(
                _formater_rejet(idx, ligne, config.COLONNES_VENTES, "ligne incomplète")
            )
            continue

        try:
            vente = valider_vente(ligne)
            produit = database.trouver_par_reference(connexion, vente["reference"])
            if produit is None:
                raise ErreurValidation(f"référence produit inconnue : '{vente['reference']}'")
            database.inserer_vente(
                connexion,
                produit["id"],
                vente["date"],
                vente["quantite"],
                produit["prix"],
            )
            nb_importees += 1
        except ErreurValidation as err:
            rejets.append(
                _formater_rejet(idx, ligne, config.COLONNES_VENTES, str(err))
            )

    connexion.commit()

    colonnes_rejets = ["ligne"] + config.COLONNES_VENTES + ["erreur"]
    csv_service.ecrire_csv(config.EXPORT_DIR / "rejets_ventes.csv", rejets, colonnes_rejets)
    return nb_importees, rejets


def reinitialiser_et_importer(
    connexion,
    chemin_produits=config.CSV_PRODUITS,
    chemin_ventes=None,
):
    """Vide la base puis réimporte produits.csv (et ventes.csv en option) dans une seule transaction."""
    lignes_produits = lire_csv_verifie(chemin_produits, config.COLONNES_PRODUITS)
    lignes_ventes = (
        lire_csv_verifie(chemin_ventes, config.COLONNES_VENTES)
        if chemin_ventes is not None
        else None
    )

    try:
        database.vider_tables(connexion)

        references_vues = set()
        rejets_produits = []
        nb_importes = 0

        for idx, ligne in enumerate(lignes_produits, start=2):
            if None in ligne or any(ligne.get(col) is None for col in config.COLONNES_PRODUITS):
                rejets_produits.append(
                    _formater_rejet(idx, ligne, config.COLONNES_PRODUITS, "ligne incomplète")
                )
                continue
            try:
                produit = valider_produit(ligne)
                ref = produit["reference"]
                if ref in references_vues:
                    raise ErreurValidation(f"référence en doublon : '{ref}'")
                references_vues.add(ref)
                database.inserer_produit(connexion, produit)
                nb_importes += 1
            except ErreurValidation as err:
                rejets_produits.append(
                    _formater_rejet(idx, ligne, config.COLONNES_PRODUITS, str(err))
                )

        if lignes_ventes is not None:
            rejets_ventes = []
            for idx, ligne in enumerate(lignes_ventes, start=2):
                if None in ligne or any(ligne.get(col) is None for col in config.COLONNES_VENTES):
                    rejets_ventes.append(
                        _formater_rejet(idx, ligne, config.COLONNES_VENTES, "ligne incomplète")
                    )
                    continue
                try:
                    vente = valider_vente(ligne)
                    produit = database.trouver_par_reference(connexion, vente["reference"])
                    if produit is None:
                        raise ErreurValidation(f"référence produit inconnue : '{vente['reference']}'")
                    database.inserer_vente(
                        connexion,
                        produit["id"],
                        vente["date"],
                        vente["quantite"],
                        produit["prix"],
                    )
                except ErreurValidation as err:
                    rejets_ventes.append(
                        _formater_rejet(idx, ligne, config.COLONNES_VENTES, str(err))
                    )
            csv_service.ecrire_csv(
                config.EXPORT_DIR / "rejets_ventes.csv",
                rejets_ventes,
                ["ligne"] + config.COLONNES_VENTES + ["erreur"],
            )

        connexion.commit()
    except Exception:
        connexion.rollback()
        raise

    csv_service.ecrire_csv(
        config.EXPORT_DIR / "rejets_produits.csv",
        rejets_produits,
        ["ligne"] + config.COLONNES_PRODUITS + ["erreur"],
    )
    return nb_importes, rejets_produits


def enregistrer_vente(connexion, reference, quantite):
    """Enregistre une vente du jour (RG4, RG5, RG6, RG10).

    Retourne (montant, nouveau_stock, alerte).
    """
    ref = nettoyer_texte(reference).upper()
    if not ref:
        raise ErreurMetier("La référence produit est obligatoire.")
    if not isinstance(quantite, int) or isinstance(quantite, bool) or quantite <= 0:
        raise ErreurMetier("La quantité vendue doit être un entier strictement positif.")

    produit = database.trouver_par_reference(connexion, ref)
    if produit is None:
        raise ErreurMetier(f"Produit introuvable : '{ref}'.")

    stock_actuel = produit["quantite"]
    if quantite > stock_actuel:
        raise ErreurMetier(
            f"Stock insuffisant pour {ref} (disponible : {stock_actuel}, demandé : {quantite})."
        )

    nouveau_stock = stock_actuel - quantite
    montant = round(quantite * produit["prix"], 2)
    date_jour = date.today().isoformat()

    try:
        database.inserer_vente(connexion, produit["id"], date_jour, quantite, produit["prix"])
        database.modifier_quantite(connexion, produit["id"], nouveau_stock)
        connexion.commit()
    except sqlite3.Error:
        connexion.rollback()
        raise

    alerte = nouveau_stock <= produit["seuil_alerte"]
    return montant, nouveau_stock, alerte


def statistiques(connexion):
    """Retourne un dictionnaire d'indicateurs (socle + bonus)."""
    produits = database.lister_produits(connexion)
    alertes = database.produits_en_alerte(connexion)
    return {
        "nb_produits": len(produits),
        "valeur_stock": round(database.valeur_stock(connexion), 2),
        "ca_total": round(database.chiffre_affaires_total(connexion), 2),
        "alertes": alertes,
        "ca_par_categorie": database.ca_par_categorie(connexion),
        "top_produits": database.top_produits(connexion),
    }


def ajouter_produit(connexion, donnees):
    """BONUS – Ajoute un produit saisi au clavier (réutilise valider_produit, RG1), puis commit()."""
    try:
        produit = valider_produit(donnees)
    except ErreurValidation as err:
        raise ErreurMetier(str(err)) from err

    if database.trouver_par_reference(connexion, produit["reference"]) is not None:
        raise ErreurMetier(f"La référence '{produit['reference']}' existe déjà.")

    try:
        produit_id = database.inserer_produit(connexion, produit)
        connexion.commit()
        return produit_id
    except sqlite3.Error:
        connexion.rollback()
        raise


def changer_prix(connexion, reference, nouveau_prix):
    """BONUS – Modifie le prix d'un produit existant (RG2), puis commit()."""
    ref = nettoyer_texte(reference).upper()
    if database.trouver_par_reference(connexion, ref) is None:
        raise ErreurMetier(f"Produit introuvable : '{ref}'.")
    try:
        prix_valide = convertir_prix(nouveau_prix)
    except ErreurValidation as err:
        raise ErreurMetier(str(err)) from err

    try:
        database.modifier_prix(connexion, ref, prix_valide)
        connexion.commit()
        return prix_valide
    except sqlite3.Error:
        connexion.rollback()
        raise


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit jamais vendu (RG7), puis commit()."""
    ref = nettoyer_texte(reference).upper()
    produit = database.trouver_par_reference(connexion, ref)
    if produit is None:
        raise ErreurMetier(f"Produit introuvable : '{ref}'.")

    if database.compter_ventes_produit(connexion, produit["id"]) > 0:
        raise ErreurMetier(
            f"Suppression impossible : le produit '{ref}' possède un historique de ventes."
        )

    try:
        database.supprimer_produit(connexion, ref)
        connexion.commit()
    except sqlite3.Error:
        connexion.rollback()
        raise


def exporter_rapports(connexion):
    """BONUS – Écrit alertes_stock.csv, ca_par_categorie.csv et top_produits.csv dans config.EXPORT_DIR."""
    alertes = [dict(row) for row in database.produits_en_alerte(connexion)]
    csv_service.ecrire_csv(
        config.EXPORT_DIR / "alertes_stock.csv",
        alertes,
        config.COLONNES_PRODUITS,
    )

    ca_cat = [dict(row) for row in database.ca_par_categorie(connexion)]
    csv_service.ecrire_csv(
        config.EXPORT_DIR / "ca_par_categorie.csv",
        ca_cat,
        ["categorie", "nb_articles", "ca"],
    )

    top = [dict(row) for row in database.top_produits(connexion)]
    csv_service.ecrire_csv(
        config.EXPORT_DIR / "top_produits.csv",
        top,
        ["reference", "nom", "quantite_vendue", "ca"],
    )
