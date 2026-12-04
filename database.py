"""Couche DONNÉES – accès à la base SQLite."""
import sqlite3
import config


def get_connexion(db_path=None):
    """Ouvre une connexion (config.DB_PATH par défaut, ":memory:" pour les tests)."""
    cible = config.DB_PATH if db_path is None else db_path
    cx = sqlite3.connect(cible)
    cx.row_factory = sqlite3.Row
    cx.execute("PRAGMA foreign_keys = ON;")
    return cx


def initialiser_base(connexion):
    """Lit config.SCHEMA_PATH et exécute le script (executescript)."""
    script = config.SCHEMA_PATH.read_text(encoding="utf-8")
    connexion.executescript(script)
    connexion.execute("PRAGMA foreign_keys = ON;")


def vider_tables(connexion):
    """Supprime toutes les ventes puis tous les produits (respect de la clé étrangère). Pas de commit()."""
    connexion.execute("DELETE FROM ventes;")
    connexion.execute("DELETE FROM produits;")


def inserer_produit(connexion, produit):
    """Insère un produit (dict propre issu de valider_produit). Retourne l'id créé. Pas de commit()."""
    cur = connexion.execute(
        """
        INSERT INTO produits (reference, nom, categorie, prix, quantite, seuil_alerte, fournisseur)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            produit["reference"],
            produit["nom"],
            produit["categorie"],
            produit["prix"],
            produit["quantite"],
            produit["seuil_alerte"],
            produit["fournisseur"],
        ),
    )
    return cur.lastrowid


def lister_produits(connexion):
    """Retourne tous les produits triés par référence."""
    cur = connexion.execute("SELECT * FROM produits ORDER BY reference ASC;")
    return cur.fetchall()


def trouver_par_reference(connexion, reference):
    """Retourne le produit (sqlite3.Row) ou None."""
    cur = connexion.execute(
        "SELECT * FROM produits WHERE reference = ?;",
        (reference.strip().upper(),),
    )
    return cur.fetchone()


def rechercher_produits(connexion, mot_cle):
    """Produits dont le nom OU la catégorie contient mot_cle, triés par nom (insensible à la casse et accents)."""
    cible = (mot_cle or "").strip().casefold()
    cur = connexion.execute("SELECT * FROM produits ORDER BY nom ASC;")
    produits = cur.fetchall()
    if not cible:
        return produits
    return [
        p for p in produits
        if cible in p["nom"].casefold() or cible in p["categorie"].casefold()
    ]


def modifier_quantite(connexion, produit_id, quantite):
    """Met à jour le stock d'un produit. Pas de commit()."""
    connexion.execute(
        "UPDATE produits SET quantite = ? WHERE id = ?;",
        (quantite, produit_id),
    )


def inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire):
    """Insère une vente. Pas de commit()."""
    cur = connexion.execute(
        """
        INSERT INTO ventes (produit_id, date_vente, quantite, prix_unitaire)
        VALUES (?, ?, ?, ?)
        """,
        (produit_id, date_vente, quantite, prix_unitaire),
    )
    return cur.lastrowid


def produits_en_alerte(connexion):
    """Produits dont quantite <= seuil_alerte (RG6), du plus faible stock au plus élevé."""
    cur = connexion.execute(
        """
        SELECT * FROM produits
        WHERE quantite <= seuil_alerte
        ORDER BY quantite ASC, reference ASC;
        """
    )
    return cur.fetchall()


def chiffre_affaires_total(connexion):
    """Somme de quantite * prix_unitaire sur toutes les ventes (0 s'il n'y en a aucune)."""
    cur = connexion.execute(
        "SELECT COALESCE(SUM(quantite * prix_unitaire), 0.0) AS ca FROM ventes;"
    )
    return float(cur.fetchone()["ca"])


def valeur_stock(connexion):
    """Somme de prix * quantite sur tous les produits."""
    cur = connexion.execute(
        "SELECT COALESCE(SUM(prix * quantite), 0.0) AS valeur FROM produits;"
    )
    return float(cur.fetchone()["valeur"])


def modifier_prix(connexion, reference, prix):
    """BONUS – Modifie le prix. Retourne le nombre de lignes modifiées (rowcount). Pas de commit()."""
    cur = connexion.execute(
        "UPDATE produits SET prix = ? WHERE reference = ?;",
        (prix, reference.strip().upper()),
    )
    return cur.rowcount


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit. Retourne le nombre de lignes supprimées. Pas de commit()."""
    cur = connexion.execute(
        "DELETE FROM produits WHERE reference = ?;",
        (reference.strip().upper(),),
    )
    return cur.rowcount


def compter_ventes_produit(connexion, produit_id):
    """BONUS – Nombre de ventes d'un produit (utile pour RG7)."""
    cur = connexion.execute(
        "SELECT COUNT(*) AS nb FROM ventes WHERE produit_id = ?;",
        (produit_id,),
    )
    return int(cur.fetchone()["nb"])


def ca_par_categorie(connexion):
    """BONUS – CA et nombre d'articles par catégorie (JOIN + GROUP BY), CA décroissant."""
    cur = connexion.execute(
        """
        SELECT
            p.categorie AS categorie,
            COUNT(DISTINCT p.id) AS nb_articles,
            COALESCE(SUM(v.quantite * v.prix_unitaire), 0.0) AS ca
        FROM produits p
        LEFT JOIN ventes v ON v.produit_id = p.id
        GROUP BY p.categorie
        ORDER BY ca DESC, p.categorie ASC;
        """
    )
    return cur.fetchall()


def top_produits(connexion, limite=5):
    """BONUS – Les produits les plus vendus en quantité."""
    cur = connexion.execute(
        """
        SELECT
            p.reference AS reference,
            p.nom AS nom,
            COALESCE(SUM(v.quantite), 0) AS quantite_vendue,
            COALESCE(SUM(v.quantite * v.prix_unitaire), 0.0) AS ca
        FROM produits p
        JOIN ventes v ON v.produit_id = p.id
        GROUP BY p.id, p.reference, p.nom
        ORDER BY quantite_vendue DESC, ca DESC
        LIMIT ?;
        """,
        (limite,),
    )
    return cur.fetchall()
