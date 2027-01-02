"""
Tests automatiques de la mesure du rythme.

Les tests vérifient les intervalles calculés à partir de listes d'instants.

Branchement : aucun.
Documentation : instruction assert de Python.
https://docs.python.org/3/reference/simple_stmts.html#assert
Auteur : Alexandre MAI--EMERY
Lancement : python -m tests.test_mesure (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests de la mesure passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

from src.serrure.mesure import mesurer_intervalles


def test_mesurer_intervalles() -> None:
    """
    Vérifie les intervalles pour quatre frappes, aucune frappe et une seule.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    instants = [1.0, 1.5, 1.75, 2.75]
    intervalles_attendus = [500.0, 250.0, 1000.0]
    intervalles_calcules = mesurer_intervalles(instants)
    assert intervalles_calcules == intervalles_attendus
    assert not mesurer_intervalles([])
    assert not mesurer_intervalles([1.0])


test_mesurer_intervalles()
print("Tous les tests de la mesure passent.")
