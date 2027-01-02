"""
Raccords entre le programme principal et le code des autres membres.

Le programme principal (src/serrure/principal.py) appelle les deux
fonctions de ce fichier. Chacune contient un bloc « À FAIRE » qui dit qui la
complète et avec quoi. En attendant, une ligne provisoire permet au
programme de tourner : aucun rythme n'est reconnu.

Pour compléter une fonction : importer les fonctions nécessaires en haut du
fichier, remplacer la ligne provisoire, puis supprimer le bloc « À FAIRE ».
Le nom, les paramètres et le type de retour ne changent pas.

Branchement : LED RGB, voir src/actionneurs/led_rgb.py.
Documentation : doc/fonctionnement.md.
Auteur : Alexandre MAI--EMERY
"""

from src.actionneurs.led_rgb import LedRgb


def reconnaitre_rythme(intervalles: list[float]) -> str:
    """
    Cherche le rythme enregistré qui correspond aux intervalles frappés.

    Paramètres :
    - intervalles : intervalles entre les frappes, en millisecondes.
    Hypothèses : la liste est vide s'il n'y a eu qu'une seule frappe ; la base
    est préparée (preparer_base).
    Retourne : le nom du rythme reconnu, ou "" si aucun ne correspond.
    """
    # ======================== À FAIRE : F3 (Tony) ========================
    # 1. Lire tous les rythmes avec lire_rythmes
    #    (src/base_de_donnees/rythmes.py).
    # 2. Pour chacun, calculer ses intervalles avec bpm et frappes.
    # 3. Les comparer à intervalles, avec sa tolérance (tolerance_ms).
    # 4. Retourner le nom du premier rythme qui correspond, sinon "".
    # =====================================================================
    print("Provisoire (F3), intervalles en ms :", intervalles)
    return ""


def signaler_resultat(led: LedRgb, accepte: bool) -> None:
    """
    Allume la LED en vert si l'ouverture est acceptée, en rouge sinon.

    La fonction n'attend pas et n'éteint pas la LED : le programme principal
    l'éteint quand la boîte est prête à écouter.

    Paramètres :
    - led : LED qui signale le résultat ;
    - accepte : True si l'ouverture est acceptée, False sinon.
    Hypothèses : la LED est déjà configurée.
    Retourne : rien.
    """
    # ======================== À FAIRE : F5 (Tony) ========================
    # Appeler led.afficher(rouge, vert, bleu), avec des valeurs de 0 à 255 :
    # vert si accepte vaut True, rouge sinon.
    # =====================================================================
    print("Provisoire (F5), accepté :", accepte, "LED :", led)
