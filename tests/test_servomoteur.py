"""
Tests de la fonction calculer_rapport_cyclique du servomoteur.

La fonction est définie dans src/actionneurs/servomoteur.py.

Le module servomoteur importe RPi.GPIO, qui n'existe que sur le Raspberry
Pi : ces tests se lancent sur le Pi, depuis la racine du dépôt, avec
python -m tests.test_servomoteur (le servomoteur ne bouge pas).
Résultat attendu : le message « Tous les tests du servomoteur passent. » ;
sinon, une AssertionError indique le test qui échoue.
Auteur : Alexandre MAI--EMERY
"""

from src.actionneurs.servomoteur import calculer_rapport_cyclique


def test_calculer_rapport_cyclique() -> None:
    """
    Vérifie la conversion d'un angle en rapport cyclique.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    # Limites et milieu : 0,9 ms, 1,5 ms et 2,1 ms sur une période de 20 ms.
    assert calculer_rapport_cyclique(0) == 4.5
    assert calculer_rapport_cyclique(60) == 7.5
    assert calculer_rapport_cyclique(120) == 10.5
    assert calculer_rapport_cyclique(30) == 6.0
    # Angles hors limites : ramenés à 0 ou à 120 degrés.
    assert calculer_rapport_cyclique(-10) == 4.5
    assert calculer_rapport_cyclique(200) == 10.5


test_calculer_rapport_cyclique()
print("Tous les tests du servomoteur passent.")
