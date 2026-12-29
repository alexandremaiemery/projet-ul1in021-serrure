"""
Tests de la détection des frappes (src/serrure/detection.py).

Branchement : aucun, les mesures sont écrites dans le test.
Documentation : règle reprise de detecter_frappes (tests/essai_frappes.py).
Lancement : depuis la racine du dépôt, python -m tests.test_detection
Résultat attendu : le message « Tous les tests de la détection passent. »
Auteur : Alexandre MAI--EMERY
"""

from src.serrure.detection import analyser_mesure


def test_analyser_mesure() -> None:
    """
    Vérifie les frappes trouvées dans une suite de sept lectures.

    Hypothèses : aucune.
    Retourne : rien.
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
    Retourne : rien.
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


test_analyser_mesure()
test_vibration_longue()
print("Tous les tests de la détection passent.")
