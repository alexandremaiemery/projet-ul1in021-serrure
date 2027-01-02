"""
Essai du bouton : affiche l'état du bouton à chaque changement.

Branchement : bouton sur le port numérique D24 du HAT.
Documentation : voir src/capteurs/bouton.py.
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m tests.essai_bouton ; arrêt avec Ctrl + C.
Résultat attendu : « Bouton appuyé. » à chaque appui, « Bouton relâché. »
à chaque relâchement, même pour un appui bref.
"""

import time

from src.capteurs.bouton import Bouton

# Pause entre deux lectures, en secondes : un appui plus court passerait
# inaperçu entre deux lectures.
PAUSE_ENTRE_LECTURES: float = 0.01


def lancer_essai() -> None:
    """
    Lit le bouton en boucle et affiche chaque changement d'état.

    Hypothèses : le bouton est branché ; l'essai tourne jusqu'à Ctrl + C.
    Retourne : rien.
    """
    bouton = Bouton()
    etat = bouton.est_appuye()
    print(f"État initial du bouton : {'appuyé' if etat else 'relâché'}")
    try:
        while True:
            # Une seule lecture par tour, pour comparer toujours la même
            # valeur.
            nouvel_etat = bouton.est_appuye()
            if nouvel_etat != etat:
                etat = nouvel_etat
                if etat:
                    print("Bouton appuyé.")
                else:
                    print("Bouton relâché.")
            time.sleep(PAUSE_ENTRE_LECTURES)
    finally:
        # Libère la broche même quand l'essai est arrêté par Ctrl + C.
        bouton.fermer()


lancer_essai()
