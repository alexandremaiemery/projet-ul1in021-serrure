"""
Tests de la détection des frappes (src/serrure/detection.py).

Branchement : aucun, les mesures sont écrites dans le test.
Documentation : règle reprise de detecter_frappes (tests/essai_frappes.py).
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi ou sur Mac (smbus2 ne fonctionne pas sous Windows),
depuis la racine du dépôt, python -m tests.test_detection
Résultat attendu : le message « Tous les tests de la détection passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

from src.serrure.detection import (
    analyser_mesure,
    calculer_reference_et_seuil,
    ecoute_terminee,
)


def test_analyser_mesure() -> None:
    """
    Vérifie les frappes trouvées dans une suite de sept lectures.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    seuil = 0.10
    delai = 0.08
    dernier_depassement = -1.0

    resultat, dernier_depassement = analyser_mesure(
        0.0, 0.01, seuil, delai, dernier_depassement
    )

    assert resultat is False

    resultat, dernier_depassement = analyser_mesure(
        0.01, 0.30, seuil, delai, dernier_depassement
    )

    assert resultat is True
    assert dernier_depassement == 0.01

    resultat, dernier_depassement = analyser_mesure(
        0.02, 0.05, seuil, delai, dernier_depassement
    )

    assert resultat is False

    resultat, dernier_depassement = analyser_mesure(
        0.030, 0.20, seuil, delai, dernier_depassement
    )

    assert resultat is False

    resultat, dernier_depassement = analyser_mesure(
        0.120, 0.02, seuil, delai, dernier_depassement
    )

    assert resultat is False

    resultat, dernier_depassement = analyser_mesure(
        0.135, 0.25, seuil, delai, dernier_depassement
    )

    assert resultat is True
    assert dernier_depassement == 0.135

    resultat, dernier_depassement = analyser_mesure(
        0.260, 0.40, seuil, delai, dernier_depassement
    )

    assert resultat is True
    assert dernier_depassement == 0.260


def test_vibration_longue() -> None:
    """
    Vérifie qu'une vibration qui dure ne crée pas une seconde frappe.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    resultat, dernier_depassement = analyser_mesure(
        0.010, 0.30, 0.10, 0.08, -1.0
    )
    assert resultat is True

    resultat, dernier_depassement = analyser_mesure(
        0.070, 0.20, 0.10, 0.08, dernier_depassement
    )
    assert resultat is False

    # 0,11 s après le début de la frappe, mais 0,05 s après la vibration.
    resultat, dernier_depassement = analyser_mesure(
        0.120, 0.20, 0.10, 0.08, dernier_depassement
    )
    assert resultat is False


def test_reference_et_seuil() -> None:
    """
    Vérifie la référence et le seuil calculés à partir de mesures au repos.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    reference, seuil = calculer_reference_et_seuil(
        [1.02, 1.04, 1.03, 1.03, 1.02, 1.04]
    )
    assert abs(reference - 1.03) < 0.000001
    assert abs(seuil - 0.05) < 0.000001

    reference, seuil = calculer_reference_et_seuil([1.030, 1.031, 1.029])
    assert abs(reference - 1.030) < 0.000001
    assert abs(seuil - 0.02) < 0.000001


def test_ecoute_terminee() -> None:
    """
    Vérifie la condition d'arrêt de l'écoute dans cinq situations.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    # Sans frappe : l'écoute dure INTERVALLE_COMMANDES (1 seconde).
    assert not ecoute_terminee(100.5, 100.0, [])
    assert ecoute_terminee(101.0, 100.0, [])
    # Après une frappe : elle dure DUREE_MAXIMALE (10,5 secondes).
    assert not ecoute_terminee(105.0, 99.5, [100.0])
    assert ecoute_terminee(110.5, 99.5, [100.0])
    assert ecoute_terminee(112.0, 99.5, [100.0, 108.0])


test_analyser_mesure()
test_vibration_longue()
test_reference_et_seuil()
test_ecoute_terminee()
print("Tous les tests de la détection passent.")
