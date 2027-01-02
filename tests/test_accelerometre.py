"""
Tests des fonctions de calcul de src/capteurs/accelerometre.py.

Ces fonctions n'utilisent pas le capteur, mais le module importe smbus2, qui
ne fonctionne pas sous Windows : les tests se lancent sur le Pi ou sur Mac.

Branchement : aucun.
Documentation : instruction assert de Python.
https://docs.python.org/3/reference/simple_stmts.html#assert
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi ou sur Mac (smbus2 ne fonctionne pas sous Windows),
depuis la racine du dépôt, python -m tests.test_accelerometre
Résultat attendu : le message « Tous les tests de l'accéléromètre
passent. » ; sinon, une AssertionError indique le test qui échoue.
"""

from src.capteurs.accelerometre import assembler_deux_octets, calculer_norme


def test_assembler_deux_octets() -> None:
    """
    Vérifie la conversion de deux octets en entier signé sur 16 bits.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    # Octets lus sur le Pi le 11 décembre 2026.
    assert assembler_deux_octets(149, 255) == -107
    assert assembler_deux_octets(100, 0) == 100
    assert assembler_deux_octets(220, 0) == 220
    # Cas limites du complément à deux.
    assert assembler_deux_octets(0, 0) == 0
    assert assembler_deux_octets(255, 127) == 32767
    assert assembler_deux_octets(0, 128) == -32768
    assert assembler_deux_octets(255, 255) == -1


def test_calculer_norme() -> None:
    """
    Vérifie le calcul de la norme d'un vecteur d'accélération.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert calculer_norme(0, 0, 0) == 0
    assert calculer_norme(3, 4, 0) == 5
    assert calculer_norme(0, 0, -1) == 1
    # Nombres à virgule : on accepte un très petit écart d'arrondi.
    assert abs(calculer_norme(1, 1, 1) - 3 ** (1 / 2)) < 1e-9


test_assembler_deux_octets()
test_calculer_norme()
print("Tous les tests de l'accéléromètre passent.")
