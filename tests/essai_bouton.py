"""
Essai du bouton sur le Raspberry Pi : affiche l'état du bouton (appuyé ou
relâché) dans le terminal.
Hypothèses : le bouton est branché sur le port D24 du HAT ; le test se lance
depuis la racine du dépôt avec python -m tests.essai_bouton ; on l'arrête
avec Ctrl + C.
Retourne : rien (le résultat se lit dans le terminal).
"""

import time

from src.capteurs.bouton import Bouton

bouton = Bouton()
etat = bouton.est_appuye()
print(f"État initial du bouton : {'appuyé' if etat else 'relâché'}")
try:
    while True:
        # Une seule lecture par tour, pour comparer toujours la même valeur.
        nouvel_etat = bouton.est_appuye()
        if nouvel_etat != etat:
            etat = nouvel_etat
            if etat:
                print("Bouton appuyé.")
            else:
                print("Bouton relâché.")
        # Vérifie l'état toutes les 0,01 s : un appui plus court passerait
        # inaperçu entre deux lectures.
        time.sleep(0.01)
finally:
    bouton.fermer()
