"""
Tests automatiques de la règle du statut de la boîte.

Les tests vérifient les quatre cas : boîte verrouillée ou ouverte, bouton
relâché ou appuyé.

Branchement : aucun.
Documentation : instruction assert de Python.
https://docs.python.org/3/reference/simple_stmts.html#assert
Auteur : Alexandre MAI--EMERY
Lancement : python -m tests.test_statut (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests du statut passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

from src.serrure.statut import calculer_statut


def test_calculer_statut() -> None:
    """
    Vérifie le nouveau statut dans les quatre cas.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert calculer_statut("verrouillee", False) == "verrouillee"
    assert calculer_statut("verrouillee", True) == "verrouillee"
    assert calculer_statut("ouverte", False) == "ouverte"
    assert calculer_statut("ouverte", True) == "verrouillee"


test_calculer_statut()
print("Tous les tests du statut passent.")
