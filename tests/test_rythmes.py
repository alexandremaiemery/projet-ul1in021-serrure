"""
Tests des fonctions de src/base_de_donnees/rythmes.py.

Les tests utilisent une base dans un dossier temporaire, supprimé à la fin :
la vraie base n'est pas modifiée.

Branchement : aucun.
Documentation : https://docs.python.org/3/library/tempfile.html
Auteur : Tony VAN HYFTE
Lancement : python -m tests.test_rythmes (depuis la racine du dépôt)
Résultat attendu : le message « Tous les tests des rythmes passent. » ;
sinon, une AssertionError indique le test qui échoue.
"""

import os
import tempfile

from src.base_de_donnees.creation import preparer_base
from src.base_de_donnees.rythmes import (
    ajouter_rythme,
    lire_rythme,
    lire_rythmes,
    modifier_rythme,
    supprimer_rythme,
)


def test_ajouter_et_lire() -> None:
    """
    Vérifie la lecture sur une base vide, puis après deux ajouts.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        assert lire_rythmes(chemin) == []
        assert lire_rythme(1, chemin) is None

        premier = ajouter_rythme("Toc toc", 100, 1, "0,4", 40, chemin)
        second = ajouter_rythme("L'entrée", 60, 2, "0,4,16", 80, chemin)

        rythmes = lire_rythmes(chemin)
        assert [rythme["id"] for rythme in rythmes] == [premier, second]
        assert lire_rythme(second, chemin) == {
            "id": second,
            "nom": "L'entrée",
            "bpm": 60,
            "nombre_mesures": 2,
            "frappes": "0,4,16",
            "tolerance_ms": 80,
        }


def test_modifier() -> None:
    """
    Vérifie que seul le rythme choisi est modifié.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        premier = ajouter_rythme("Toc toc", 100, 1, "0,4", 40, chemin)
        second = ajouter_rythme("Garage", 120, 2, "0,4,8", 60, chemin)
        avant = lire_rythme(second, chemin)

        modifier_rythme(premier, "Toc", 90, 3, "0,8,32", 50, chemin)
        assert lire_rythme(premier, chemin) == {
            "id": premier,
            "nom": "Toc",
            "bpm": 90,
            "nombre_mesures": 3,
            "frappes": "0,8,32",
            "tolerance_ms": 50,
        }
        assert lire_rythme(second, chemin) == avant

        # Un identifiant inconnu ne crée pas de rythme.
        modifier_rythme(999, "Rien", 90, 1, "0,4", 40, chemin)
        assert len(lire_rythmes(chemin)) == 2


def test_supprimer() -> None:
    """
    Vérifie que seul le rythme choisi est supprimé.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, "test.db")
        preparer_base(chemin)
        premier = ajouter_rythme("Toc toc", 100, 1, "0,4", 40, chemin)
        second = ajouter_rythme("Garage", 120, 2, "0,4,8", 60, chemin)

        supprimer_rythme(premier, chemin)
        assert lire_rythme(premier, chemin) is None
        assert [rythme["id"] for rythme in lire_rythmes(chemin)] == [second]


test_ajouter_et_lire()
test_modifier()
test_supprimer()
print("Tous les tests des rythmes passent.")
