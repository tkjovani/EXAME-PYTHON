# Conception Technique — Projet TechStock

## 1. Architecture modulaire

Le projet est découpé en modules spécialisés afin de séparer l'accès aux données, la validation, la logique métier et l'interface utilisateur :

* `main.py` : Point d'entrée CLI, affichage du menu interactif et orchestration des actions utilisateur.
* `csv_service.py` : Lecture brute des fichiers CSV (`fournisseurs.csv`, `articles.csv`, `mouvements.csv`) avec gestion des encodages et délimiteurs.
* `validation.py` : Nettoyage, normalisation des types/dates et application des contrôles métier avant insertion (RG1 à RG6).
* `database.py` : Connexion SQLite (`PRAGMA foreign_keys = ON`), exécution de `schema.sql`, insertions transactionnelles et journalisation des rejets.
* `metier.py` : Requêtes analytiques, calculs d'indicateurs (valorisation, ruptures, alertes, rotations — RG7 à RG10) et export des 4 rapports Markdown.
* `schema.sql` : Définition relationnelle des 4 tables (`fournisseurs`, `articles`, `mouvements`, `rejets_import`) et de leurs contraintes d'intégrité.

---

## 2. Matrice de traçabilité (Règles de gestion → Code)

| Règle | Description synthétique | Module & Fonction cible | Contrainte SQL associée |
| :--- | :--- | :--- | :--- |
| **RG1** | Nettoyage des chaînes, espaces, casse et séparateurs décimaux | `validation.py` → `nettoyer_chaine()`, `normaliser_float()` | `NOT NULL` |
| **RG2** | Unicité des codes (`code_fournisseur`, `code_article`) et rejet des doublons | `validation.py` → `valider_fournisseurs()`, `valider_articles()` | `PRIMARY KEY` |
| **RG3** | Intégrité référentielle : fournisseur existant pour chaque article, article existant pour chaque mouvement | `validation.py` → `valider_articles()`, `valider_mouvements()` | `FOREIGN KEY ... REFERENCES` |
| **RG4** | Types de mouvements autorisés (`ENTREE`, `SORTIE`, `AJUSTEMENT`), dates ISO valides, interdiction de stock négatif sur `SORTIE` | `validation.py` → `valider_mouvements()` | `CHECK(type_mouvement IN (...))`, `CHECK(stock_actuel >= 0)` |
| **RG5** | Mise à jour transactionnelle du `stock_actuel` lors de chaque mouvement valide | `database.py` → `inserer_mouvement_et_maj_stock()` | Transaction SQLite (`COMMIT` / `ROLLBACK`) |
| **RG6** | Traçabilité systématique de toute ligne rejetée (fichier, ligne, contenu brut, motif) | `database.py` → `enregistrer_rejet()` | Table `rejets_import` |
| **RG7** | Détection des articles en rupture de stock (`stock_actuel == 0`) | `metier.py` → `lister_ruptures()` | `stock_actuel = 0` |
| **RG8** | Détection des articles en alerte de réapprovisionnement (`0 < stock_actuel <= seuil_alerte`) | `metier.py` → `lister_alertes_seuil()` | `stock_actuel > 0 AND stock_actuel <= seuil_alerte` |
| **RG9** | Calcul de la valorisation du stock (`stock_actuel * prix_unitaire`) globale et par catégorie/fournisseur | `metier.py` → `calculer_valorisation()` | `CHECK(prix_unitaire > 0)` |
| **RG10** | Analyse des rotations (cumul entrées/sorties, top articles actifs, articles sans mouvement) | `metier.py` → `analyser_rotations()` | Agrégations `SUM` / `LEFT JOIN` |

---

## 3. Modèle relationnel (SQLite)

* **`fournisseurs`** (`code_fournisseur` PK, `nom`, `ville`, `delai_livraison_jours`, `email`)
* **`articles`** (`code_article` PK, `designation`, `categorie`, `prix_unitaire`, `stock_actuel`, `seuil_alerte`, `code_fournisseur` FK)
* **`mouvements`** (`id_mouvement` PK AUTOINCREMENT, `date_mouvement`, `code_article` FK, `type_mouvement`, `quantite`, `motif`)
* **`rejets_import`** (`id_rejet` PK AUTOINCREMENT, `fichier_source`, `numero_ligne`, `donnees_brutes`, `motif_rejet`, `date_rejet`)

---

## 4. Bibliothèques retenues

* **Bibliothèque standard Python :** `sqlite3` (base de données), `csv` (lecture CSV), `datetime` (normalisation/validation des dates), `pathlib` (gestion portable des chemins), `re` (nettoyage regex).
* **Tests :** `pytest` pour les tests unitaires et d'intégration.
