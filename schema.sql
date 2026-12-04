PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS ventes;
DROP TABLE IF EXISTS produits;

CREATE TABLE produits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL UNIQUE,
    nom TEXT NOT NULL CHECK (length(trim(nom)) > 0),
    categorie TEXT NOT NULL CHECK (length(trim(categorie)) > 0),
    prix REAL NOT NULL CHECK (prix > 0),
    quantite INTEGER NOT NULL DEFAULT 0 CHECK (quantite >= 0),
    seuil_alerte INTEGER NOT NULL DEFAULT 5 CHECK (seuil_alerte >= 0),
    fournisseur TEXT NOT NULL DEFAULT 'Inconnu'
);

CREATE TABLE ventes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER NOT NULL,
    date_vente TEXT NOT NULL,
    quantite INTEGER NOT NULL CHECK (quantite > 0),
    prix_unitaire REAL NOT NULL CHECK (prix_unitaire > 0),
    FOREIGN KEY (produit_id) REFERENCES produits(id)
        ON DELETE RESTRICT
);

CREATE INDEX idx_produits_reference ON produits(reference);
CREATE INDEX idx_produits_categorie ON produits(categorie);
CREATE INDEX idx_ventes_produit ON ventes(produit_id);
