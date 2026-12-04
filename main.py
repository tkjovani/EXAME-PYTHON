"""Couche PRÉSENTATION – menu en ligne de commande."""
import sqlite3

import config
import database
import metier
from metier import ErreurMetier


def afficher_produits(produits):
    """Affiche une liste de produits sous forme de tableau aligné (f-strings)."""
    if not produits:
        print("Aucun produit à afficher.")
        return

    entete = (
        f"{'Réf.':<8} {'Nom':<28} {'Catégorie':<14} "
        f"{'Prix (€)':>9} {'Stock':>6} {'Seuil':>6} {'Fournisseur':<14}"
    )
    print("\n" + entete)
    print("-" * len(entete))
    for p in produits:
        alerte_tag = " (!)" if p["quantite"] <= p["seuil_alerte"] else ""
        print(
            f"{p['reference']:<8} {p['nom']:<28} {p['categorie']:<14} "
            f"{p['prix']:>9.2f} {p['quantite']:>6} {p['seuil_alerte']:>6} "
            f"{p['fournisseur']:<14}{alerte_tag}"
        )


def saisir_entier(message):
    """Redemande la saisie tant que l'utilisateur ne tape pas un nombre entier."""
    while True:
        valeur = input(message).strip()
        try:
            return int(valeur)
        except ValueError:
            print("Saisie invalide : veuillez entrer un nombre entier.")


def menu():
    print("""
===== TechStock =====
1. Importer produits.csv (et ventes.csv) — réinitialise la base
2. Lister les produits
3. Rechercher un produit
4. Enregistrer une vente
5. Alertes de stock
6. Statistiques
7. Ajouter un produit (Bonus)
8. Modifier le prix d'un produit (Bonus)
9. Supprimer un produit (Bonus)
10. Exporter les rapports CSV (Bonus)
0. Quitter""")
    return input("Votre choix : ").strip()


def main():
    connexion = database.get_connexion()
    database.initialiser_base(connexion)
    while True:
        choix = menu()
        try:
            if choix == "1":
                chemin_ventes = config.CSV_VENTES if config.CSV_VENTES.exists() else None
                nb, rejets = metier.reinitialiser_et_importer(
                    connexion,
                    chemin_produits=config.CSV_PRODUITS,
                    chemin_ventes=chemin_ventes,
                )
                print(f"Import terminé : {nb} produit(s) importé(s), {len(rejets)} rejet(s).")
            elif choix == "2":
                produits = database.lister_produits(connexion)
                afficher_produits(produits)
            elif choix == "3":
                mot_cle = input("Mot-clé (nom ou catégorie) : ").strip()
                resultats = database.rechercher_produits(connexion, mot_cle)
                afficher_produits(resultats)
            elif choix == "4":
                ref = input("Référence du produit : ").strip()
                qte = saisir_entier("Quantité vendue : ")
                montant, nouveau_stock, alerte = metier.enregistrer_vente(connexion, ref, qte)
                print(f"Vente enregistrée : {montant:.2f} € | Nouveau stock : {nouveau_stock}")
                if alerte:
                    print("ALERTE : le stock est passé sous ou au niveau du seuil d'alerte !")
            elif choix == "5":
                alertes = database.produits_en_alerte(connexion)
                print(f"\n--- Produits en alerte de stock ({len(alertes)}) ---")
                afficher_produits(alertes)
            elif choix == "6":
                stats = metier.statistiques(connexion)
                print("\n--- Statistiques TechStock ---")
                print(f"Nombre de produits : {stats['nb_produits']}")
                print(f"Valeur du stock    : {stats['valeur_stock']:.2f} €")
                print(f"Chiffre d'affaires : {stats['ca_total']:.2f} €")
                print(f"Produits en alerte : {len(stats['alertes'])}")
                if stats["ca_par_categorie"]:
                    print("\nCA par catégorie :")
                    for row in stats["ca_par_categorie"]:
                        print(f"  - {row['categorie']:<15} : {row['ca']:>8.2f} € ({row['nb_articles']} art.)")
                if stats["top_produits"]:
                    print("\nTop produits vendus :")
                    for row in stats["top_produits"]:
                        print(f"  - {row['reference']} ({row['nom']}) : {row['quantite_vendue']} vendus ({row['ca']:.2f} €)")
            elif choix == "7":
                donnees = {
                    "reference": input("Référence : "),
                    "nom": input("Nom : "),
                    "categorie": input("Catégorie : "),
                    "prix": input("Prix (€) : "),
                    "quantite": input("Quantité initiale : "),
                    "seuil_alerte": input("Seuil d'alerte (vide = défaut) : "),
                    "fournisseur": input("Fournisseur (vide = Inconnu) : "),
                }
                metier.ajouter_produit(connexion, donnees)
                print("Produit ajouté avec succès.")
            elif choix == "8":
                ref = input("Référence du produit : ")
                nouveau_prix = input("Nouveau prix (€) : ")
                prix_maj = metier.changer_prix(connexion, ref, nouveau_prix)
                print(f"Prix mis à jour : {prix_maj:.2f} €")
            elif choix == "9":
                ref = input("Référence du produit à supprimer : ")
                metier.supprimer_produit(connexion, ref)
                print("Produit supprimé avec succès.")
            elif choix == "10":
                metier.exporter_rapports(connexion)
                print(f"Rapports exportés dans {config.EXPORT_DIR}")
            elif choix == "0":
                break
            else:
                print("Choix invalide.")
        except (ErreurMetier, FileNotFoundError) as e:
            print(f"Erreur : {e}")
        except UnicodeDecodeError:
            print("Erreur : un fichier CSV n'est pas encodé en UTF-8.")
        except sqlite3.Error as e:
            connexion.rollback()
            print(f"Erreur de base de données : {e}")
    connexion.close()
    print("Au revoir !")


if __name__ == "__main__":
    main()
