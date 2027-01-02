"""
Programme principal de la serrure à frappes.

Le programme tourne en permanence sur le Raspberry Pi. Boîte verrouillée, il
écoute les frappes et les demandes d'ouverture du site. Boîte ouverte, il
attend l'appui sur le bouton qui la referme. La comparaison des rythmes et
la LED passent par src/serrure/raccords.py.

Branchement : accéléromètre, bouton, servomoteur, LED RGB et buzzer, voir
src/capteurs/ et src/actionneurs/.
Documentation : instructions while et try de Python.
https://docs.python.org/3/reference/compound_stmts.html
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt,
python -m src.serrure.principal ; arrêt avec Ctrl + C.
"""

import time

from src.actionneurs.buzzer import Buzzer
from src.actionneurs.led_rgb import LedRgb
from src.actionneurs.servomoteur import Servomoteur
from src.base_de_donnees.creation import preparer_base
from src.base_de_donnees.journal import ajouter_evenement
from src.capteurs.accelerometre import Accelerometre
from src.capteurs.bouton import Bouton
from src.serrure.boite import (
    appliquer_bouton,
    ouvrir_verrou,
    verrouiller_au_demarrage,
)
from src.serrure.demandes import ouverture_demandee
from src.serrure.detection import (
    calculer_reference_et_seuil,
    ecouter_frappes,
    mesurer_repos,
)
from src.serrure.mesure import mesurer_intervalles
from src.serrure.raccords import reconnaitre_rythme, signaler_resultat
from src.serrure.statut import STATUT_OUVERTE, STATUT_VERROUILLEE

# Pause entre deux lectures du bouton, en secondes.
PAUSE_ENTRE_LECTURES: float = 0.01
# Temps laissé à la boîte pour ne plus vibrer avant la mesure au repos, en
# secondes, à régler avec la boîte.
PAUSE_STABILISATION: float = 1.0

# Mots écrits dans le journal, communs avec le site (voir
# doc/fonctionnement.md).
EVENEMENT_TENTATIVE: str = "tentative"
EVENEMENT_OUVERTURE_SITE: str = "ouverture_site"
EVENEMENT_FERMETURE: str = "fermeture"
RESULTAT_ACCEPTE: str = "accepte"
RESULTAT_REFUSE: str = "refuse"


def calibrer(accelerometre: Accelerometre) -> tuple[float, float]:
    """
    Attend que la boîte soit stable, puis calcule la référence et le seuil.

    Paramètres :
    - accelerometre : capteur des frappes.
    Hypothèses : l'accéléromètre est déjà configuré et personne ne touche la
    boîte pendant la mesure.
    Retourne : un tuple (norme de référence, seuil), en g.
    """
    time.sleep(PAUSE_STABILISATION)
    normes = mesurer_repos(accelerometre)
    return calculer_reference_et_seuil(normes)


def traiter_tentative(
    instants: list[float],
    servomoteur: Servomoteur,
    led: LedRgb,
    buzzer: Buzzer,
) -> str:
    """
    Ouvre la boîte si le rythme frappé est reconnu, sinon la laisse fermée.

    En cas de refus, le buzzer sonne en plus du signal de la LED (F20).

    Paramètres :
    - instants : instants des frappes du rythme, en secondes ;
    - servomoteur : servomoteur qui tient le verrou ;
    - led : LED qui signale le résultat ;
    - buzzer : buzzer qui sonne en cas de refus.
    Hypothèses : instants contient au moins une frappe ; la boîte est
    verrouillée ; le servomoteur, la LED et le buzzer sont déjà configurés et
    la base préparée.
    Retourne : le statut de la boîte après la tentative.
    """
    intervalles = mesurer_intervalles(instants)
    nom_rythme = reconnaitre_rythme(intervalles)
    # Un nom vide veut dire qu'aucun rythme enregistré ne correspond.
    accepte = nom_rythme != ""
    signaler_resultat(led, accepte)
    if accepte:
        statut = ouvrir_verrou(servomoteur)
        ajouter_evenement(EVENEMENT_TENTATIVE, RESULTAT_ACCEPTE, nom_rythme)
        return statut
    buzzer.biper()
    ajouter_evenement(EVENEMENT_TENTATIVE, RESULTAT_REFUSE)
    return STATUT_VERROUILLEE


def ouvrir_depuis_site(servomoteur: Servomoteur, led: LedRgb) -> str:
    """
    Ouvre la boîte à la demande du site.

    Paramètres :
    - servomoteur : servomoteur qui tient le verrou ;
    - led : LED qui signale l'ouverture.
    Hypothèses : la boîte est verrouillée ; le servomoteur et la LED sont déjà
    configurés et la base préparée.
    Retourne : le statut de la boîte après ouverture.
    """
    signaler_resultat(led, True)
    statut = ouvrir_verrou(servomoteur)
    ajouter_evenement(EVENEMENT_OUVERTURE_SITE, RESULTAT_ACCEPTE)
    return statut


def gerer_boite_verrouillee(
    accelerometre: Accelerometre,
    servomoteur: Servomoteur,
    led: LedRgb,
    buzzer: Buzzer,
) -> str:
    """
    Attend un rythme ou une demande du site, puis traite ce qui arrive.

    Paramètres :
    - accelerometre : capteur des frappes ;
    - servomoteur : servomoteur qui tient le verrou ;
    - led : LED qui signale le résultat ;
    - buzzer : buzzer qui sonne en cas de refus.
    Hypothèses : la boîte est verrouillée ; le matériel est déjà configuré et
    la base préparée.
    Retourne : le statut de la boîte après la tentative ou la demande.
    """
    # La boîte vient de bouger ou de recevoir des frappes : l'ancienne
    # référence n'est plus sûre.
    reference, seuil = calibrer(accelerometre)
    # LED éteinte : la boîte est prête à écouter.
    led.eteindre()
    print("Boîte verrouillée, prête à écouter.")
    instants: list[float] = []
    while not instants:
        if ouverture_demandee():
            return ouvrir_depuis_site(servomoteur, led)
        # Rend une liste vide s'il n'y a pas de frappe, ce qui permet de
        # relire les demandes du site.
        instants = ecouter_frappes(accelerometre, reference, seuil)
    return traiter_tentative(instants, servomoteur, led, buzzer)


def gerer_boite_ouverte(bouton: Bouton, servomoteur: Servomoteur) -> str:
    """
    Attend l'appui sur le bouton, qui referme la boîte.

    Paramètres :
    - bouton : bouton qui referme la boîte ;
    - servomoteur : servomoteur qui tient le verrou.
    Hypothèses : la boîte est ouverte ; le bouton et le servomoteur sont déjà
    configurés et la base préparée.
    Retourne : le statut de la boîte après la fermeture.
    """
    print("Boîte ouverte, appuie sur le bouton pour la refermer.")
    statut = STATUT_OUVERTE
    while statut == STATUT_OUVERTE:
        statut = appliquer_bouton(statut, bouton, servomoteur)
        time.sleep(PAUSE_ENTRE_LECTURES)
    ajouter_evenement(EVENEMENT_FERMETURE, RESULTAT_ACCEPTE)
    # Oublie les demandes faites pendant que la boîte était déjà ouverte,
    # sinon elle se rouvrirait aussitôt.
    ouverture_demandee()
    return statut


def lancer_programme() -> None:
    """
    Prépare la base et le matériel, puis gère la boîte sans fin.

    Hypothèses : tout le matériel est branché ; le programme est lancé depuis
    la racine du dépôt.
    Retourne : rien ; le programme s'arrête avec Ctrl + C.
    """
    preparer_base()
    accelerometre = Accelerometre()
    bouton = Bouton()
    servomoteur = Servomoteur()
    led = LedRgb()
    buzzer = Buzzer()
    try:
        statut = verrouiller_au_demarrage(servomoteur)
        # Oublie les demandes faites pendant que le programme était arrêté.
        ouverture_demandee()
        while True:
            if statut == STATUT_VERROUILLEE:
                statut = gerer_boite_verrouillee(
                    accelerometre, servomoteur, led, buzzer
                )
            else:
                statut = gerer_boite_ouverte(bouton, servomoteur)
    finally:
        # Libère le matériel même quand le programme est arrêté par Ctrl + C.
        led.eteindre()
        led.fermer()
        buzzer.fermer()
        servomoteur.fermer()
        bouton.fermer()
        accelerometre.fermer()


if __name__ == "__main__":
    lancer_programme()
