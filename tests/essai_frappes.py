"""
Essai de détection des frappes sur le couvercle de la boîte.

Pour chaque série : 2 s de repos pour mesurer la référence et le bruit,
puis 10 s pendant lesquelles on tape. Le script compte les frappes
détectées et les compare au nombre de frappes réellement faites.

Branchement : accéléromètre sur un port I2C du HAT, fixé sous le couvercle.
Documentation : voir src/capteurs/accelerometre.py.
Auteur : Alexandre MAI--EMERY
Lancement : sur le Pi, depuis la racine du dépôt, boîte fermée et immobile,
python -m tests.essai_frappes
Résultat attendu : autant de frappes détectées que de frappes faites, et
aucune frappe détectée pendant une série sans frappe.
"""

import time

from src.capteurs.accelerometre import Accelerometre, calculer_norme

# Nombre de séries, durée du repos et durée d'une série, en secondes.
NOMBRE_DE_SERIES: int = 4
DUREE_REPOS: float = 2.0
DUREE_SERIE: float = 10.0
# Seuil de frappe = MULTIPLICATEUR_BRUIT × bruit au repos, sans descendre
# sous SEUIL_MINIMUM (en g).
MULTIPLICATEUR_BRUIT: int = 5
SEUIL_MINIMUM: float = 0.02
# Temps de calme, en secondes, avant d'accepter une nouvelle frappe. Il doit
# rester plus court que l'intervalle le plus court d'un rythme : une
# double-croche à 120 BPM, soit 0,125 s (règles de analyse.md).
DELAI_ENTRE_FRAPPES: float = 0.08


def mesurer_repos(
    accelerometre: Accelerometre, duree: float
) -> tuple[float, float, int]:
    """
    Mesure la référence et le bruit de l'accéléromètre au repos.

    Paramètres :
    - accelerometre : capteur des frappes ;
    - duree : temps de la mesure, en secondes.
    Hypothèses : la boîte ne bouge pas pendant la mesure ; duree est
    strictement positive.
    Retourne : un tuple (référence, bruit, nombre de lectures) : la moyenne
    des normes, le plus grand écart à cette moyenne et le nombre de
    lectures faites.
    """
    normes: list[float] = []
    debut = time.perf_counter()
    while time.perf_counter() - debut < duree:
        x, y, z = accelerometre.lire()
        normes.append(calculer_norme(x, y, z))
    reference = sum(normes) / len(normes)
    bruit = 0.0
    for norme in normes:
        bruit = max(bruit, abs(norme - reference))
    return reference, bruit, len(normes)


def enregistrer_serie(
    accelerometre: Accelerometre, reference: float, duree: float
) -> list[tuple[float, float]]:
    """
    Lit l'accéléromètre en continu pendant une série.

    Paramètres :
    - accelerometre : capteur des frappes ;
    - reference : norme de l'accélération au repos, en g ;
    - duree : temps de la série, en secondes.
    Hypothèses : duree est strictement positive.
    Retourne : la liste des mesures, chacune sous la forme (instant en
    secondes depuis le début, écart en g entre la norme et la référence).
    """
    mesures: list[tuple[float, float]] = []
    debut = time.perf_counter()
    instant = 0.0
    while instant < duree:
        x, y, z = accelerometre.lire()
        instant = time.perf_counter() - debut
        ecart = abs(calculer_norme(x, y, z) - reference)
        mesures.append((instant, ecart))
    return mesures


def detecter_frappes(
    mesures: list[tuple[float, float]], seuil: float, delai: float
) -> list[list[float]]:
    """
    Repère les frappes dans une série de mesures.

    Une frappe commence par un écart supérieur au seuil, après au moins
    delai secondes sans écart supérieur au seuil.

    Paramètres :
    - mesures : mesures de la série, sous la forme (instant en secondes, écart
      en g) ;
    - seuil : écart à partir duquel une mesure compte, en g ;
    - delai : temps minimal sans dépassement entre deux frappes, en secondes.
    Hypothèses : mesures est triée par instant croissant ; seuil et delai sont
    strictement positifs.
    Retourne : la liste des frappes, chacune sous la forme [instant de la
    frappe, plus grand écart de la frappe].
    """
    frappes: list[list[float]] = []
    dernier_depassement = -1000.0
    for instant, ecart in mesures:
        if ecart > seuil:
            if instant - dernier_depassement > delai:
                # Nouvelle frappe.
                frappes.append([instant, ecart])
            elif ecart > frappes[-1][1]:
                # Même frappe : on garde son plus grand écart.
                frappes[-1][1] = ecart
            dernier_depassement = instant
    return frappes


def afficher_resultats(
    mesures: list[tuple[float, float]],
    frappes: list[list[float]],
    bruit: float,
) -> None:
    """
    Affiche le bilan d'une série : cadence, plus grand écart et frappes.

    Pour chaque frappe, affiche son instant, son pic et l'intervalle avec la
    frappe précédente.

    Paramètres :
    - mesures : mesures de la série, rendues par enregistrer_serie ;
    - frappes : frappes de la série, rendues par detecter_frappes ;
    - bruit : plus grand écart au repos, en g.
    Hypothèses : mesures et frappes viennent de la même série ; bruit est
    positif ou nul.
    Retourne : rien.
    """
    pic_maximum = 0.0
    for _, ecart in mesures:
        pic_maximum = max(pic_maximum, ecart)
    print(f"Lectures par seconde : {len(mesures) / DUREE_SERIE:.0f}")
    print(f"Plus grand écart de la série : {pic_maximum:.4f} g")
    # Instant de la frappe précédente, pour afficher l'intervalle entre deux
    # frappes (utile pour vérifier les rythmes rapides).
    instant_precedent = -1.0
    for instant, pic in frappes:
        ligne = f"  t = {instant:.2f} s, pic {pic:.4f} g"
        if bruit > 0:
            ligne += f" ({pic / bruit:.1f} fois le bruit)"
        if instant_precedent >= 0:
            ligne += (
                f", {instant - instant_precedent:.3f} s après la précédente"
            )
        print(ligne)
        instant_precedent = instant


def lancer_essai() -> None:
    """
    Enchaîne les séries de repos et de frappes, puis affiche le total.

    Hypothèses : l'accéléromètre est fixé sous le couvercle et la boîte
    est posée sur un support stable.
    Retourne : rien.
    """
    accelerometre = Accelerometre()
    total_attendues = 0
    total_detectees = 0
    try:
        for numero in range(1, NOMBRE_DE_SERIES + 1):
            print(f"\nSérie {numero} sur {NOMBRE_DE_SERIES}")
            input("Ne touche plus la boîte, puis appuie sur Entrée : ")
            # Pause pour que la vibration de la touche Entrée soit passée.
            time.sleep(1)

            print(f"Repos pendant {DUREE_REPOS} s, ne bouge pas...")
            reference, bruit, nombre = mesurer_repos(
                accelerometre, DUREE_REPOS
            )
            seuil = max(MULTIPLICATEUR_BRUIT * bruit, SEUIL_MINIMUM)
            print(f"Référence : {reference:.4f} g")
            print(f"Bruit au repos (écart max) : {bruit:.4f} g")
            print(f"Seuil de frappe : {seuil:.4f} g")
            print(
                f"Lectures par seconde au repos : {nombre / DUREE_REPOS:.0f}"
            )

            print(f"Tape maintenant, pendant {DUREE_SERIE} s !")
            mesures = enregistrer_serie(accelerometre, reference, DUREE_SERIE)
            print("Fin de la série.")

            frappes = detecter_frappes(mesures, seuil, DELAI_ENTRE_FRAPPES)
            afficher_resultats(mesures, frappes, bruit)

            attendues = int(input("Combien de frappes as-tu faites ? "))
            print(f"Détectées : {len(frappes)} sur {attendues} faites.")
            total_attendues += attendues
            total_detectees += len(frappes)

        print(
            f"\nTotal : {total_detectees} détectées, {total_attendues} faites."
        )
    finally:
        # Ferme le bus même si l'essai est interrompu (Ctrl + C).
        accelerometre.fermer()


lancer_essai()
