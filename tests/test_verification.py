"""
Tests des fonctions de src/site_web/verification.py.

Branchement : aucun.
Documentation : instruction assert de Python.
https://docs.python.org/3/reference/simple_stmts.html#assert
Auteur : Tony VAN HYFTE
Lancement : python -m tests.test_verification (depuis la racine du dépôt)
Résultat attendu : « Tous les tests de la vérification passent. » ;
sinon, une erreur indique le test qui échoue.
"""

from src.site_web.verification import (
    verifier_mot_de_passe,
    verifier_profil,
    verifier_rythme,
)


def test_rythmes_valides() -> None:
    """
    Vérifie des rythmes valides, dont ceux qui durent exactement 10 s.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert verifier_rythme("Toc toc", 100, 1, [0, 4]) == ""
    assert verifier_rythme("Long", 72, 3, [0, 47]) == ""
    assert verifier_rythme("Long", 120, 5, [0, 79]) == ""


def test_rythmes_refuses() -> None:
    """
    Vérifie que chaque règle refuse un rythme qui ne la respecte pas.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert "nom" in verifier_rythme("", 100, 1, [0, 4])
    assert "trop long" in verifier_rythme("a" * 51, 100, 1, [0, 4])
    assert "mesures au maximum" in verifier_rythme("Toc", 71, 3, [0, 4])
    assert "en dehors" in verifier_rythme("Toc", 100, 1, [0, 16])
    assert "en dehors" in verifier_rythme("Toc", 100, 1, [-1, 4])
    assert "au moins 2" in verifier_rythme("Toc", 100, 1, [])
    assert "au moins 2" in verifier_rythme("Toc", 100, 1, [4, 4])


def test_profil() -> None:
    """
    Vérifie le nom et la forme de l'adresse mail.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert verifier_profil("Alice", "alice@exemple.fr") == ""
    assert "un nom" in verifier_profil("", "alice@exemple.fr")
    assert "trop long" in verifier_profil("a" * 51, "alice@exemple.fr")
    for adresse in ["", "alice", "alice@exemple", "a b@exemple.fr"]:
        assert "adresse" in verifier_profil("Alice", adresse)


def test_mot_de_passe() -> None:
    """
    Vérifie le mot de passe et sa confirmation.

    Hypothèses : aucune.
    Retourne : rien ; lève une AssertionError si un résultat est faux.
    """
    assert verifier_mot_de_passe("secret", "secret") == ""
    assert "vide" in verifier_mot_de_passe("", "")
    assert "différents" in verifier_mot_de_passe("secret", "Secret")


test_rythmes_valides()
test_rythmes_refuses()
test_profil()
test_mot_de_passe()
print("Tous les tests de la vérification passent.")
