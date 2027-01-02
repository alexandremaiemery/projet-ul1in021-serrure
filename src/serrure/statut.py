"""
Règle du statut de la boîte (F12).

Le module détermine le nouveau statut de la boîte à partir du statut actuel
et de l'état du bouton. La lecture du bouton et la commande du servomoteur
sont faites ailleurs, ce qui permet de tester la règle sans matériel.

Branchement : aucun, le module ne fait que des calculs.
Documentation : instruction if de Python.
https://docs.python.org/3/reference/compound_stmts.html#if
Auteur : Alexandre MAI--EMERY
"""

# Les deux statuts, écrits comme dans la table « etat » de la base.
STATUT_VERROUILLEE: str = "verrouillee"
STATUT_OUVERTE: str = "ouverte"


def calculer_statut(statut_boite: str, bouton_appuye: bool) -> str:
    """
    Détermine le nouveau statut de la boîte.

    Paramètres :
    - statut_boite : statut actuel de la boîte ;
    - bouton_appuye : True si le bouton est appuyé, False sinon.
    Hypothèses : statut_boite vaut STATUT_VERROUILLEE ou STATUT_OUVERTE.
    Retourne : le nouveau statut.
    """
    if statut_boite not in [STATUT_VERROUILLEE, STATUT_OUVERTE]:
        raise ValueError("Statut invalide")
    # Le bouton ne sert qu'à refermer une boîte ouverte.
    if statut_boite == STATUT_OUVERTE and bouton_appuye:
        return STATUT_VERROUILLEE
    return statut_boite
