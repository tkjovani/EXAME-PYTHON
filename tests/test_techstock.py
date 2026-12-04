"""Tests automatisés – Socle et Bonus (Étape 9). Lancer : python -m pytest -v"""
import pytest

import database
import metier
from metier import ErreurMetier
from validation import ErreurValidation, convertir_prix, valider_date, valider_vente


# --- Tests de validation (Étape 4) ---
def test_prix_avec_virgule():
    assert convertir_prix("7,50") == 7.5


def test_prix_vide_refuse():
    with pytest.raises(ErreurValidation):
        convertir_prix("")


def test_prix_nan_ou_inf_refuse():
    with pytest.raises(ErreurValidation):
        convertir_prix("nan")
    with pytest.raises(ErreurValidation):
        convertir_prix("inf")


# --- Test d'import CSV réel (data/produits.csv : 23 valides + 3 rejets) ---
def test_import_produits(connexion):
    nb, rejets = metier.importer_produits(connexion)
    assert nb == 23
    assert len(rejets) == 3


# --- Les 5 tests obligatoires du socle ---
def test_vente_decremente_stock(connexion):
    """MET-01 : une vente valide décrémente le stock en base et calcule le montant."""
    metier.importer_produits(connexion)
    avant = database.trouver_par_reference(connexion, "REF001")["quantite"]
    montant, nouveau_stock, alerte = metier.enregistrer_vente(connexion, "REF001", 5)
    apres = database.trouver_par_reference(connexion, "REF001")["quantite"]

    assert montant == round(5 * 19.90, 2)
    assert nouveau_stock == avant - 5
    assert apres == avant - 5
    assert alerte is False


def test_vente_superieure_au_stock(connexion):
    """MET-02 : une vente supérieure au stock disponible est refusée sans modifier la base."""
    metier.importer_produits(connexion)
    avant = database.trouver_par_reference(connexion, "REF004")["quantite"]  # stock = 2
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(connexion, "REF004", avant + 1)
    apres = database.trouver_par_reference(connexion, "REF004")["quantite"]
    assert apres == avant


def test_vente_quantite_nulle(connexion):
    """LIM-01 : une vente avec quantité <= 0 est refusée."""
    metier.importer_produits(connexion)
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(connexion, "REF001", 0)
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(connexion, "REF001", -2)


def test_alerte_quantite_egale_seuil(connexion):
    """LIM-03 : un produit dont quantite == seuil_alerte est bien en alerte (RG6)."""
    metier.importer_produits(connexion)
    # REF003 a quantite=8, seuil_alerte=3 -> après vente de 5, quantite=3 == seuil_alerte
    _, nouveau_stock, alerte = metier.enregistrer_vente(connexion, "REF003", 5)
    assert nouveau_stock == 3
    assert alerte is True
    refs_alerte = [p["reference"] for p in database.produits_en_alerte(connexion)]
    assert "REF003" in refs_alerte


def test_recherche_avec_accents(connexion):
    """FON-05 : la recherche ignore la casse y compris sur les lettres accentuées."""
    metier.importer_produits(connexion)
    res_min = database.rechercher_produits(connexion, "écran")
    res_maj = database.rechercher_produits(connexion, "ÉCRAN")
    assert len(res_min) >= 2
    assert [r["reference"] for r in res_min] == [r["reference"] for r in res_maj]


# --- Tests Bonus ---
def test_import_ventes_ne_modifie_pas_stock(connexion):
    """RG8 / RG9 : l'import historique des ventes alimente le CA sans décrémenter le stock."""
    metier.importer_produits(connexion)
    stock_avant = database.trouver_par_reference(connexion, "REF001")["quantite"]
    nb_ventes, rejets_ventes = metier.importer_ventes(connexion)
    stock_apres = database.trouver_par_reference(connexion, "REF001")["quantite"]

    assert nb_ventes > 0
    assert len(rejets_ventes) > 0
    assert stock_apres == stock_avant
    assert database.chiffre_affaires_total(connexion) > 0


def test_suppression_produit_vendu_interdite(connexion):
    """RG7 : impossible de supprimer un produit ayant déjà des ventes."""
    metier.importer_produits(connexion)
    metier.enregistrer_vente(connexion, "REF001", 1)
    with pytest.raises(ErreurMetier):
        metier.supprimer_produit(connexion, "REF001")


def test_valider_date_et_vente():
    assert valider_date("2026-10-15") == "2026-10-15"
    with pytest.raises(ErreurValidation):
        valider_date("2026-13-10")
    vente = valider_vente({"date": "2026-10-15", "reference": "ref001", "quantite": "3"})
    assert vente == {"date": "2026-10-15", "reference": "REF001", "quantite": 3}
