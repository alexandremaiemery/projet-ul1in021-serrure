"""
Mesure si l'accéléromètre voit des frappes sur le couvercle de la boîte.
Pour chaque série : 2 s de repos pour fixer la référence et le bruit,
puis 10 s pendant lesquelles on tape. Le script compte les frappes
détectées et les compare au nombre de frappes réellement faites.
Ce script se lance sur le Raspberry Pi, boîte fermée et immobile.
"""

import time

from src.capteurs.accelerometre import Accelerometre

NOMBRE_DE_SERIES = 4
DUREE_REPOS = 2.0
DUREE_SERIE = 10.0
MULTIPLICATEUR_BRUIT = 5
SEUIL_MINIMUM = 0.02
DELAI_ENTRE_FRAPPES = 0.15


def calculer_norme(x: float, y: float, z: float) -> float:
    """
    Calcule la norme du vecteur d'accélération (x, y, z).
    Hypothèses : x, y et z sont des nombres exprimés en g.
    Retourne : la norme, en g.
    """
    return (x**2 + y**2 + z**2) ** (1 / 2)


def mesurer_repos(
    accelerometre: Accelerometre, duree: float
) -> tuple[float, float, int]:
    """
    Lit l'accéléromètre pendant duree secondes, boîte immobile.
    Hypothèses : la boîte ne bouge pas pendant la mesure et duree > 0.
    Retourne : un tuple (référence, bruit, nombre de lectures), avec la
    moyenne des normes, le plus grand écart à cette moyenne et le nombre
    de lectures faites.
    """
    normes: list[float] = []
    debut = time.perf_counter()
    while time.perf_counter() - debut < duree:
        x, y, z = accelerometre.lire()
        normes.append(calculer_norme(x, y, z))
    reference = sum(normes) / len(normes)
    bruit = 0.0
    for norme in normes:
        ecart = abs(norme - reference)
        if ecart > bruit:
            bruit = ecart
    return reference, bruit, len(normes)


def enregistrer_serie(
    accelerometre: Accelerometre, reference: float, duree: float
) -> list[tuple[float, float]]:
    """
    Lit l'accéléromètre en continu pendant duree secondes.
    Hypothèses : reference est la norme au repos, en g, et duree > 0.
    Retourne : la liste des mesures (instant en s depuis le début, écart
    en g entre la norme et la référence).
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
    Repère les frappes : un écart supérieur au seuil, après au moins delai
    secondes sans écart supérieur au seuil.
    Hypothèses : mesures est triée par instant croissant, seuil > 0 et
    delai > 0.
    Retourne : la liste des frappes, chacune sous la forme
    [instant de la frappe, plus grand écart de la frappe].
    """
    frappes: list[list[float]] = []
    dernier_depassement = -1000.0
    for instant, ecart in mesures:
        if ecart > seuil:
            if instant - dernier_depassement > delai:
                frappes.append([instant, ecart])
            elif ecart > frappes[-1][1]:
                frappes[-1][1] = ecart
            dernier_depassement = instant
    return frappes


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
        reference, bruit, nombre = mesurer_repos(accelerometre, DUREE_REPOS)
        seuil = max(MULTIPLICATEUR_BRUIT * bruit, SEUIL_MINIMUM)
        print(f"Référence : {reference:.4f} g")
        print(f"Bruit au repos (écart max) : {bruit:.4f} g")
        print(f"Seuil de frappe : {seuil:.4f} g")
        print(f"Lectures par seconde au repos : {nombre / DUREE_REPOS:.0f}")

        print(f"Tape maintenant, pendant {DUREE_SERIE} s !")
        mesures = enregistrer_serie(accelerometre, reference, DUREE_SERIE)
        print("Fin de la série.")

        frappes = detecter_frappes(mesures, seuil, DELAI_ENTRE_FRAPPES)
        pic_maximum = 0.0
        for instant, ecart in mesures:
            if ecart > pic_maximum:
                pic_maximum = ecart
        print(f"Lectures par seconde : {len(mesures) / DUREE_SERIE:.0f}")
        print(f"Plus grand écart de la série : {pic_maximum:.4f} g")
        for instant, pic in frappes:
            if bruit > 0:
                print(f"  t = {instant:.2f} s, pic {pic:.4f} g "
                      f"({pic / bruit:.1f} fois le bruit)")
            else:
                print(f"  t = {instant:.2f} s, pic {pic:.4f} g")

        attendues = int(input("Combien de frappes as-tu faites ? "))
        print(f"Détectées : {len(frappes)} sur {attendues} faites.")
        total_attendues += attendues
        total_detectees += len(frappes)

    print(f"\nTotal : {total_detectees} détectées, "
          f"{total_attendues} faites.")
finally:
    accelerometre.fermer()
