# Rapport de projet – TechStock
**Auteur :** Jovanie TCHAPDIE KAWA  
**Formation :** Bachelor 3 – Administration Systèmes, Réseaux et Bases de Données (EPSI Toulouse)

---

## 1. Contexte et objectifs
L'application **TechStock** répond au besoin de fiabilisation de la gestion de stock et des ventes d'une boutique informatique. Elle remplace un suivi manuel sur fichiers CSV hétérogènes par une application Python structurée en couches s'appuyant sur une base relationnelle SQLite.

## 2. Architecture logicielle (4 couches)
- **Présentation (`main.py`)** : interface CLI interactive robuste (boucle principale, validation des saisies entières, interception propre des exceptions).
- **Métier (`metier.py`)** : implémentation des règles de gestion (`RG1` à `RG10`), orchestration des transactions (`commit` / `rollback`) et génération des fichiers de rejets et rapports.
- **Données (`csv_service.py`, `validation.py`, `database.py`)** : lecture/écriture CSV, nettoyage et typage strict (`ErreurValidation`), exécution de requêtes SQL paramétrées (`?`) sans logique métier.
- **Configuration (`config.py`, `schema.sql`)** : centralisation des chemins, constantes et contraintes relationnelles SQLite (`PRAGMA foreign_keys = ON`, `UNIQUE`, `CHECK`).

## 3. Modèle de données SQLite
- **`produits`** : `id`, `reference` (UNIQUE), `nom`, `categorie`, `prix` (`> 0`), `quantite` (`>= 0`), `seuil_alerte` (`>= 0`), `fournisseur`.
- **`ventes`** : `id`, `produit_id` (FK vers `produits.id` avec `ON DELETE RESTRICT`), `date_vente`, `quantite` (`> 0`), `prix_unitaire` (`> 0`).

## 4. Règles de gestion et qualité des données
- **Import catalogue (`RG1`–`RG3`, `RG8`)** : normalisation des références en majuscules, harmonisation des catégories accentuées (`config.CATEGORIES`), conversion des prix avec virgule et rejet systématique des doublons ou valeurs invalides dans `exports/rejets_produits.csv`.
- **Gestion des ventes (`RG4`–`RG6`, `RG10`)** : contrôle du stock disponible avant écriture, insertion atomique de la vente et décrémentation du stock dans une transaction unique, déclenchement d'alerte lorsque `quantite <= seuil_alerte`.
- **Fonctionnalités bonus (`RG7`, `RG9`)** : import de l'historique `ventes.csv` sans modifier le stock courant, ajout manuel de produit, mise à jour de prix, interdiction de supprimer un produit déjà vendu et export de rapports analytiques (`ca_par_categorie.csv`, `top_produits.csv`, `alertes_stock.csv`).

## 5. Validation et tests automatisés (`pytest`)
La suite de 12 tests automatisés (`tests/test_techstock.py`) vérifie l'ensemble du socle et des bonus sur une base SQLite en mémoire isolée (`conftest.py`) :
- Validation unitaire : prix avec virgule, champs vides, valeurs non finies (`nan`/`inf`), dates invalides.
- Intégration métier : import CSV (`23` valides / `3` rejets), décrémentation du stock (`MET-01`), refus de vente hors stock (`MET-02`), quantité nulle/négative (`LIM-01`), seuil d'alerte exact (`LIM-03`), recherche insensible à la casse et aux accents (`FON-05`), préservation du stock lors de l'import historique (`RG9`) et protection contre la suppression d'un produit vendu (`RG7`).
