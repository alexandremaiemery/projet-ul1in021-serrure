"""
Tests de la fonction calculer_prefixe de src/actionneurs/led_rgb.py.

Le module led_rgb importe RPi.GPIO, qui n'existe que sur le Raspberry Pi :
ces tests se lancent sur le Pi.

Branchement : aucun, la LED n'a pas besoin d'être branchée.
Documentation : instruction assert de Python.
https://docs.python.org/3/reference/simple_stmts.html#assert
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m tests.test_led_rgb
Résultat attendu : le message « Tous les tests de la LED RGB passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

from src.actionneurs.led_rgb import calculer_prefixe


def test_calculer_prefixe() -> None:
    """
    Vérifie l'octet de contrôle calculé pour plusieurs couleurs.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    # Éteint : les trois couleurs à 0, tous les bits de contrôle à 1.
    assert calculer_prefixe(0, 0, 0) == 255
    # Blanc : les trois couleurs au maximum, seulement les deux bits à 1.
    assert calculer_prefixe(255, 255, 255) == 192
    # Rouge, vert et bleu purs.
    assert calculer_prefixe(255, 0, 0) == 252
    assert calculer_prefixe(0, 255, 0) == 243
    assert calculer_prefixe(0, 0, 255) == 207
    # Valeurs intermédiaires, comparées à la formule de ChainableLED.
    assert calculer_prefixe(64, 128, 192) == 198


test_calculer_prefixe()
print("Tous les tests de la LED RGB passent.")
