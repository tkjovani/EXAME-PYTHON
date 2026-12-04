# Backlog Produit — Projet TechStock

## Vue d'ensemble
Application CLI en Python permettant à **TechStock** de fiabiliser ses données d'inventaire (articles, fournisseurs, mouvements) issues de fichiers CSV hétérogènes, de les stocker dans une base SQLite et de produire des indicateurs métier fiables.

---

## User Stories

### US1 — Initialisation de la base de données (RG5, RG6)
* **En tant que** gestionnaire de stock,
* **Je veux** initialiser automatiquement la base de données SQLite à partir d'un script SQL structuré,
* **Afin de** disposer d'un stockage fiable garantissant l'intégrité des relations entre fournisseurs, articles et mouvements.
* **Critères d'acceptation :**
  * Les tables `fournisseurs`, `articles`, `mouvements` et `rejets_import` sont créées sans erreur.
  * Les clés étrangères (`PRAGMA foreign_keys = ON`) et contraintes `CHECK` (prix >= 0, stock >= 0, quantite > 0, types autorisés) sont actives.
  * Une relance de l'initialisation repart proprement sans doublons ni crash.

### US2 — Import et nettoyage des fournisseurs (RG1, RG2, RG6)
* **En tant que** gestionnaire de stock,
* **Je veux** importer le fichier `fournisseurs.csv` en normalisant les formats et en filtrant les doublons ou lignes incomplètes,
* **Afin de** disposer d'un référentiel fournisseurs propre avant d'importer les articles.
* **Critères d'acceptation :**
  * Les espaces superflus sont supprimés et la casse des codes fournisseurs est harmonisée (majuscules).
  * Les délais de livraison invalides ou négatifs sont rejetés ou normalisés selon la règle définie.
  * Tout fournisseur sans code ou sans nom est rejeté et enregistré dans le journal `rejets_import`.

### US3 — Import, validation et dédoublonnage des articles (RG1, RG2, RG3, RG6)
* **En tant que** gestionnaire de stock,
* **Je veux** importer `articles.csv` en contrôlant la validité des prix, des stocks, des seuils et de l'existence du fournisseur,
* **Afin de** n'intégrer en base que des références exploitables.
* **Critères d'acceptation :**
  * Les séparateurs décimaux (virgule/point) et espaces sont nettoyés avant conversion numérique.
  * Tout article ayant un prix <= 0, un stock négatif, un seuil négatif ou un `code_fournisseur` inexistant en base est rejeté et tracé dans `rejets_import`.
  * En cas de doublon sur `code_article`, seule la première occurrence valide est conservée et les doublons suivants sont journalisés comme rejets.

### US4 — Import et contrôle de cohérence des mouvements de stock (RG1, RG4, RG5, RG6)
* **En tant que** responsable logistique,
* **Je veux** importer `mouvements.csv` en vérifiant l'existence de l'article, le type de mouvement et la cohérence des quantités,
* **Afin de** retracer l'historique exact des entrées, sorties et ajustements.
* **Critères d'acceptation :**
  * Seuls les types `ENTREE`, `SORTIE` et `AJUSTEMENT` (après normalisation) sont acceptés.
  * Les dates sont normalisées au format ISO (`YYYY-MM-DD`) ; toute date invalide entraîne le rejet de la ligne.
  * Une `SORTIE` dont la quantité dépasse le stock disponible de l'article est rejetée (RG4).
  * Chaque mouvement valide met à jour le stock de l'article concerné (RG5).

### US5 — Consultation des rejets et de la qualité des données (RG6)
* **En tant que** gestionnaire de stock,
* **Je veux** consulter le rapport détaillé des lignes rejetées lors des imports (fichier source, numéro de ligne, donnée brute, motif du rejet),
* **Afin de** corriger les anomalies à la source.
* **Critères d'acceptation :**
  * Chaque rejet est stocké dans `rejets_import` avec le motif explicite.
  * L'utilisateur peut afficher un résumé par fichier et motif dans le terminal ou exporter un rapport Markdown.

### US6 — Suivi des niveaux de stock et alertes de réapprovisionnement (RG7, RG8)
* **En tant que** responsable des achats,
* **Je veux** identifier immédiatement les articles en rupture de stock et ceux passés sous leur seuil d'alerte,
* **Afin de** déclencher les commandes fournisseurs à temps.
* **Critères d'acceptation :**
  * Tout article avec `stock_actuel == 0` est classé en **rupture de stock** (RG7).
  * Tout article avec `0 < stock_actuel <= seuil_alerte` est classé en **alerte réapprovisionnement** (RG8).
  * La liste affiche le fournisseur associé et son délai de livraison.

### US7 — Calcul de la valorisation financière et des indicateurs métier (RG9, RG10)
* **En tant que** directeur financier / responsable de gestion,
* **Je veux** obtenir la valorisation totale du stock ainsi que la répartition par catégorie et par fournisseur,
* **Afin de** piloter la valeur immobilisée et repérer les articles à forte rotation ou dormants.
* **Critères d'acceptation :**
  * La valeur d'un article est calculée via `stock_actuel * prix_unitaire` (RG9).
  * Le système calcule les volumes totaux d'entrées et de sorties par article pour identifier les top rotations et les articles sans mouvement (RG10).

### US8 — Interface CLI et génération des rapports Markdown
* **En tant que** utilisateur de l'application,
* **Je veux** naviguer via un menu interactif clair en ligne de commande et générer les 4 fichiers de synthèse `.md`,
* **Afin de** exploiter l'outil sans écrire de requêtes SQL manuelles.
* **Critères d'acceptation :**
  * Le menu propose : import complet, affichage des indicateurs, consultation des alertes/ruptures, consultation des rejets, génération des rapports et quitter.
  * Aucune saisie invalide dans le menu ne fait planter le programme.
