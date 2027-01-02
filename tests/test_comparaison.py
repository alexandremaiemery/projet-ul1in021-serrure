"""
Tests de la comparaison des rythmes (src/serrure/comparaison.py).

Branchement : aucun, les intervalles sont écrits dans le test.
Documentation : instruction assert de Python.
https://docs.python.org/3/reference/simple_stmts.html#assert
Auteur : Tony VAN HYFTE
Lancement : python -m tests.test_comparaison (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests de la comparaison passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

from src.serrure.comparaison import calculer_intervalles, comparer_intervalles


def test_calculer_intervalles() -> None:
    """
    Vérifie les intervalles de plusieurs rythmes enregistrés.

    À 60 BPM, une double-croche dure 250 ms ; à 120 BPM, 125 ms.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert calculer_intervalles(60, "0,4,6,7") == [1000.0, 500.0, 250.0]
    assert calculer_intervalles(120, "0,4,16") == [500.0, 1500.0]
    # Le silence avant la première frappe ne compte pas.
    assert calculer_intervalles(60, "8,12") == [1000.0]
    # Moins de deux frappes : aucun intervalle.
    assert not calculer_intervalles(60, "4")
    assert not calculer_intervalles(60, "")


def test_comparer_intervalles() -> None:
    """
    Vérifie les rythmes acceptés et refusés, dont la limite exacte.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    rythme = [1000.0, 500.0]
    assert comparer_intervalles(rythme, [1000.0, 500.0], 0)
    assert comparer_intervalles(rythme, [1030.0, 475.0], 40)
    # Un écart égal à la tolérance est accepté, dans les deux sens.
    assert comparer_intervalles(rythme, [1040.0, 460.0], 40)
    assert not comparer_intervalles(rythme, [1041.0, 500.0], 40)
    # Un seul intervalle faux suffit à refuser le rythme.
    assert not comparer_intervalles(rythme, [1000.0, 541.0], 40)
    # Le nombre de frappes doit être le même.
    assert not comparer_intervalles(rythme, [1000.0], 40)
    assert not comparer_intervalles(rythme, [1000.0, 500.0, 500.0], 40)


test_calculer_intervalles()
test_comparer_intervalles()
print("Tous les tests de la comparaison passent.")
