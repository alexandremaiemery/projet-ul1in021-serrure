"""
Tests de la fonction creer_tables de src/base_de_donnees/creation.py.

Les tests utilisent une base en mémoire (":memory:") : aucun fichier n'est
créé.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/sqlite3.html
Auteur : Alexandre MAI--EMERY
Lancement : python -m tests.test_creation_base (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests de la base passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

import sqlite3

from src.base_de_donnees.creation import creer_tables


def lister_tables(connexion: sqlite3.Connection) -> list[str]:
    """
    Donne les noms des tables de la base, dans l'ordre alphabétique.

    Hypothèses : la connexion est ouverte.
    Retourne : la liste des noms de tables.
    """
    resultat = connexion.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    )
    return [ligne[0] for ligne in resultat.fetchall()]


def test_creer_tables() -> None:
    """
    Vérifie que les quatre tables existent après la création.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    connexion = sqlite3.connect(":memory:")
    creer_tables(connexion)
    noms = lister_tables(connexion)
    assert "rythmes" in noms
    assert "journal" in noms
    assert "commandes" in noms
    assert "etat" in noms
    connexion.close()


def test_creer_tables_deux_fois() -> None:
    """
    Vérifie qu'une seconde création ne change rien et garde les données.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    connexion = sqlite3.connect(":memory:")
    creer_tables(connexion)
    connexion.execute(
        "INSERT INTO etat (nom, valeur) VALUES (?, ?)",
        ("statut_boite", "verrouillee"),
    )
    creer_tables(connexion)
    ligne = connexion.execute(
        "SELECT valeur FROM etat WHERE nom = ?", ("statut_boite",)
    ).fetchone()
    assert ligne[0] == "verrouillee"
    connexion.close()


test_creer_tables()
test_creer_tables_deux_fois()
print("Tous les tests de la base passent.")
