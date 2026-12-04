# TechStock – Gestion de stock et de ventes

## Équipe

- Jovanie TCHAPDIE KAWA – Architecture, développement Python/SQLite et tests automatisés

## Présentation

TechStock est une application en ligne de commande (CLI) développée en Python avec SQLite permettant de fiabiliser la gestion d'inventaire et de ventes d'une boutique informatique. Elle nettoie et valide les catalogues issus de fichiers CSV hétérogènes, trace systématiquement les lignes rejetées, sécurise les transactions de vente et produit les indicateurs de pilotage (valeur du stock, chiffre d'affaires, alertes de réapprovisionnement).

## Fonctionnalités

Socle :

- [x] Import et validation de `produits.csv` (avec fichier de rejets `exports/rejets_produits.csv`)
- [x] Stockage des produits et ventes dans SQLite avec contraintes d'intégrité (`schema.sql`)
- [x] Liste et recherche de produits (insensible à la casse et aux accents)
- [x] Enregistrement d'une vente (contrôle du stock et transaction atomique)
- [x] Alertes de stock (`quantite <= seuil_alerte`)
- [x] Statistiques : chiffre d'affaires total et valeur du stock
- [x] Menu en ligne de commande robuste et suite de tests `pytest`

Bonus réalisés :

- [x] Import historique de `ventes.csv` sans altérer le stock courant (`exports/rejets_ventes.csv`)
- [x] Ajout manuel d'un produit, modification de prix et suppression contrôlée (interdite si vendu)
- [x] Statistiques avancées : chiffre d'affaires par catégorie et top des produits vendus
- [x] Export des rapports CSV (`alertes_stock.csv`, `ca_par_categorie.csv`, `top_produits.csv`)

## Installation

    cd techstock
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

## Lancement

    python main.py

## Tests

    python -m pytest -v

## Architecture

    techstock/
    ├── config.py              # Constantes, chemins et référentiel des catégories autorisées
    ├── csv_service.py         # Lecture et écriture générique de fichiers CSV (séparateur ;)
    ├── validation.py          # Nettoyage et validation des types, prix, dates et produits (RG1-RG3)
    ├── database.py            # Accès SQLite paramétré, requêtes analytiques et agrégations
    ├── metier.py              # Règles de gestion RG1-RG10, transactions commit/rollback et exports
    ├── main.py                # Interface CLI interactive et gestion des erreurs utilisateur
    ├── schema.sql             # Script DDL de création des tables produits et ventes
    ├── backlog.md             # User Stories et critères d'acceptation
    ├── conception.md          # Architecture et matrice de traçabilité des règles de gestion
    ├── journal_de_bord_IA.md  # Suivi des interactions avec l'assistant IA
    ├── data/                  # Fichiers CSV sources (produits.csv, ventes.csv)
    ├── exports/               # Rejets d'import et rapports CSV générés
    └── tests/                 # Fixtures conftest.py et tests unitaires/intégration pytest

## Base de données

- `produits` (`id` PK AUTOINCREMENT, `reference` UNIQUE NOT NULL, `nom` NOT NULL, `categorie` NOT NULL, `prix` REAL > 0, `quantite` INT >= 0, `seuil_alerte` INT >= 0, `fournisseur` NOT NULL)
- `ventes` (`id` PK AUTOINCREMENT, `produit_id` FK -> `produits.id`, `date_vente` TEXT, `quantite` INT > 0, `prix_unitaire` REAL > 0)

## Utilisation de l'IA

L'assistant IA a été utilisé comme appui méthodologique et technique pour structurer le backlog, vérifier la cohérence du schéma SQLite avec les squelettes fournis, implémenter les validations de données et rédiger les cas limites des tests `pytest`. Chaque module a été relu, adapté aux conventions du kit et validé par l'exécution complète de la suite de tests.
