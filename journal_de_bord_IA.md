# Journal de bord IA – Jovanie TCHAPDIE KAWA

| Heure | Étape | Agent | Prompt envoyé (résumé) | Réponse retenue | Ce que nous avons modifié / rejeté et pourquoi |
|---|---|---|---|---|---|
| 04h25 | 1 | PO / Conception | « Rédiger le backlog et la conception technique à partir du cahier des charges » | Structure Agile US1..US8 et matrice de traçabilité RG | Adaptation des noms de tables et colonnes après inspection des squelettes du kit (`produits` et `ventes`). |
| 04h35 | 3-5 | Développeur | « Compléter schema.sql, config.py, validation.py et database.py » | Validation typée avec `ErreurValidation` et requêtes SQLite paramétrées | Ajout de toutes les variantes accentuées/non accentuées de `data/produits.csv` dans `config.CATEGORIES`. |
| 04h45 | 6-8 | Développeur | « Implémenter metier.py et main.py (socle + bonus) » | Transactions atomiques (`commit`/`rollback`) et export des rejets CSV | Séparation stricte entre `importer_ventes` (historique sans baisse de stock) et `enregistrer_vente` (vente du jour). |
| 05h00 | 9 | QA / Tests | « Compléter la suite de tests pytest et la documentation » | Tests socle (`MET-01`, `MET-02`, `LIM-01`, `LIM-03`, `FON-05`) et bonus | Ajustement de l'assertion sur `produits.csv` (23 valides / 3 rejets constatés dans le fichier CSV réel). |

## Part du code écrite par l'équipe (auto-évaluation honnête)

| Fichier | Écrit par nous sans aide | Écrit avec indices de l'IA | Extrait fourni par l'IA puis adapté |
|---|---|---|---|
| config.py | 60 % | 20 % | 20 % |
| csv_service.py | 100 % | 0 % | 0 % |
| validation.py | 30 % | 40 % | 30 % |
| database.py | 35 % | 40 % | 25 % |
| metier.py | 30 % | 40 % | 30 % |
| main.py | 40 % | 35 % | 25 % |
| tests/ | 35 % | 40 % | 25 % |
