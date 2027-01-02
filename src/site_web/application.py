"""
Application web FastAPI de la serrure à frappes.

Description : crée l'application, branche le dossier des fichiers statiques
et celui des pages HTML, puis déclare les routes. N'utilise jamais le
matériel : l'échange avec le programme de la serrure passe par la base
SQLite.
Branchement : aucun.
Lancement : python -m src.site_web.application (depuis la racine du dépôt)
Résultat attendu : le site répond sur http://127.0.0.1:8000/
Documentation : https://fastapi.tiangolo.com/advanced/templates/
Auteurs : Alexandre MAI--EMERY (squelette), Wojciech LYSZKOWSKI-ZACHAREK
(pages), Tony VAN HYFTE (rythmes,
compte)
"""

# Une fonction reçoit un paramètre par champ du formulaire : pylint ne doit
# pas signaler leur nombre dans ce fichier.
# pylint: disable=too-many-arguments,too-many-positional-arguments
from typing import Annotated

import uvicorn
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.base_de_donnees import comptes
from src.base_de_donnees.creation import preparer_base
from src.base_de_donnees.rythmes import (
    ajouter_rythme,
    modifier_rythme,
    supprimer_rythme,
)
from src.configuration import (
    ADRESSE_SITE,
    DOSSIER_PAGES,
    DOSSIER_STATIQUE,
    PORT_SITE,
)
from src.site_web.donnees_fictives import (
    CRITERES_TRI,
    TYPES_EVENEMENT,
    completer_rythme,
    creer_rythme_vide,
    lire_compte,
    lire_journal,
    lire_parametres,
    lire_statut_boite,
    lister_rythmes,
    trouver_rythme,
)
from src.site_web.verification import (
    verifier_mot_de_passe,
    verifier_profil,
    verifier_rythme,
)


def ajouter_compte(_request: Request) -> dict:
    """
    Rend le compte connecté disponible dans toutes les pages (menu).

    Hypothèses : aucune. FastAPI donne toujours la requête à cette fonction ;
    elle n'est pas utilisée ici et servira à lire la session plus tard.
    Retourne : un dictionnaire ajouté au contexte de chaque page.
    """
    return {"compte": lire_compte()}


app = FastAPI(title="Serrure à frappes")
app.mount("/static", StaticFiles(directory=DOSSIER_STATIQUE), name="static")
pages = Jinja2Templates(
    directory=DOSSIER_PAGES, context_processors=[ajouter_compte]
)


@app.get("/", response_class=HTMLResponse)
def afficher_connexion(request: Request) -> Response:
    """
    Affiche la page de connexion, première page du site.

    Hypothèses : le fichier index.html existe dans DOSSIER_PAGES ; la base
    est préparée.
    Retourne : la page HTML de connexion, ou une redirection vers le premier
    lancement si aucun compte n'existe.
    """
    if not comptes.compte_existe():
        return RedirectResponse("/premier-lancement", status_code=303)
    return pages.TemplateResponse(
        request=request,
        name="index.html",
        context={"titre": "Connexion"},
    )


@app.post("/connexion")
def connecter() -> RedirectResponse:
    """
    Provisoire : ouvre la page principale sans vérifier le mot de passe.

    Hypothèses : aucune, le contenu du formulaire n'est pas lu.
    Retourne : une redirection vers la page principale.
    """
    return RedirectResponse("/rythmes", status_code=303)


@app.get("/premier-lancement", response_class=HTMLResponse)
def afficher_premier_lancement(request: Request) -> Response:
    """
    Affiche la page de création du compte super-administrateur.

    Hypothèses : le fichier premier_lancement.html existe dans
    DOSSIER_PAGES ; la base est préparée.
    Retourne : la page HTML du premier lancement, ou une redirection vers la
    connexion si un compte existe déjà.
    """
    if comptes.compte_existe():
        return RedirectResponse("/", status_code=303)
    return pages.TemplateResponse(
        request=request,
        name="premier_lancement.html",
        context={"titre": "Premier lancement"},
    )


@app.post("/premier-lancement")
def creer_compte(
    request: Request,
    nom: str = Form(""),
    adresse_mail: str = Form(""),
    mot_de_passe: str = Form(""),
    confirmation: str = Form(""),
) -> Response:
    """
    Crée le compte super-administrateur, seulement s'il n'existe pas (F10).

    Hypothèses : la base est préparée ; les paramètres portent le nom des
    champs de premier_lancement.html.
    Retourne : une redirection vers la connexion, ou la page avec une erreur.
    """
    if comptes.compte_existe():
        return RedirectResponse("/", status_code=303)
    nom = nom.strip()
    adresse_mail = adresse_mail.strip()
    erreur = verifier_profil(nom, adresse_mail)
    if erreur == "":
        erreur = verifier_mot_de_passe(mot_de_passe, confirmation)
    if erreur != "":
        return pages.TemplateResponse(
            request=request,
            name="premier_lancement.html",
            context={
                "titre": "Premier lancement",
                "nom": nom,
                "adresse_mail": adresse_mail,
                "erreur": erreur,
            },
            status_code=400,
        )
    comptes.creer_compte(nom, adresse_mail, mot_de_passe)
    return RedirectResponse("/", status_code=303)


@app.post("/deconnexion")
def deconnecter() -> RedirectResponse:
    """
    Provisoire : revient à la page de connexion (aucune session à fermer).

    Hypothèses : aucune.
    Retourne : une redirection vers la page de connexion.
    """
    return RedirectResponse("/", status_code=303)


@app.get("/rythmes", response_class=HTMLResponse)
def afficher_liste_rythmes(
    request: Request, tri: str = "nom", ordre: str = "croissant"
) -> HTMLResponse:
    """
    Affiche la page principale : la liste triée des rythmes.

    Un critère de tri inconnu est remplacé par le nom.

    Hypothèses : le fichier liste_rythmes.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML principale.
    """
    if tri not in CRITERES_TRI:
        tri = "nom"
    return pages.TemplateResponse(
        request=request,
        name="liste_rythmes.html",
        context={
            "titre": "Mes rythmes",
            "rythmes": lister_rythmes(tri, ordre),
            "criteres": CRITERES_TRI,
            "tri": tri,
            "ordre": ordre,
        },
    )


@app.get("/rythmes/nouveau", response_class=HTMLResponse)
def afficher_nouveau_rythme(request: Request) -> HTMLResponse:
    """
    Affiche la page de création d'un rythme.

    Hypothèses : le fichier rythme.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML du rythme, sans frappe.
    """
    return pages.TemplateResponse(
        request=request,
        name="rythme.html",
        context={
            "titre": "Nouveau rythme",
            "rythme": creer_rythme_vide(),
            "parametres": lire_parametres(),
        },
    )


@app.get("/rythmes/{id_rythme}/modifier", response_class=HTMLResponse)
def afficher_modification(request: Request, id_rythme: int) -> HTMLResponse:
    """
    Affiche la page de modification d'un rythme.

    Hypothèses : le fichier rythme.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML du rythme, ou une erreur 404 s'il n'existe pas.
    """
    rythme = trouver_rythme(id_rythme)
    if rythme is None:
        raise HTTPException(status_code=404, detail="Rythme introuvable")
    return pages.TemplateResponse(
        request=request,
        name="rythme.html",
        context={
            "titre": "Modifier le rythme",
            "rythme": rythme,
            "parametres": lire_parametres(),
        },
    )


def refuser_rythme(
    request: Request, titre: str, rythme: dict, erreur: str
) -> HTMLResponse:
    """
    Affiche de nouveau la page du rythme avec la raison du refus.

    Hypothèses : rythme a les champs de la table « rythmes » et contient les
    valeurs envoyées, pour que l'utilisateur ne perde pas sa saisie.
    Retourne : la page HTML du rythme, avec le code 400 (demande refusée).
    """
    return pages.TemplateResponse(
        request=request,
        name="rythme.html",
        context={
            "titre": titre,
            "rythme": completer_rythme(rythme),
            "parametres": lire_parametres(),
            "erreur": erreur,
        },
        status_code=400,
    )


@app.post("/rythmes/nouveau")
def enregistrer_nouveau_rythme(
    request: Request,
    frappes: Annotated[list[int], Form(default_factory=list)],
    nom: str = Form(""),
    bpm: int = Form(ge=60, le=120),
    nombre_mesures: int = Form(ge=1, le=5),
    tolerance_ms: int = Form(ge=10, le=100),
) -> Response:
    """
    Enregistre le rythme envoyé par la page « Nouveau rythme » (F7).

    Hypothèses : la base est préparée ; les paramètres portent le nom des
    champs de rythme.html (une valeur de frappes par case cochée).
    Retourne : une redirection vers la liste, ou la page avec une erreur.
    """
    nom = nom.strip()
    frappes = sorted(set(frappes))
    texte_frappes = ",".join([str(position) for position in frappes])
    erreur = verifier_rythme(nom, bpm, nombre_mesures, frappes)
    if erreur != "":
        rythme = {
            "id": None,
            "nom": nom,
            "bpm": bpm,
            "nombre_mesures": nombre_mesures,
            "frappes": texte_frappes,
            "tolerance_ms": tolerance_ms,
        }
        return refuser_rythme(request, "Nouveau rythme", rythme, erreur)
    ajouter_rythme(nom, bpm, nombre_mesures, texte_frappes, tolerance_ms)
    return RedirectResponse("/rythmes", status_code=303)


@app.post("/rythmes/{id_rythme}/modifier")
def enregistrer_modification(
    request: Request,
    id_rythme: int,
    frappes: Annotated[list[int], Form(default_factory=list)],
    nom: str = Form(""),
    bpm: int = Form(ge=60, le=120),
    nombre_mesures: int = Form(ge=1, le=5),
    tolerance_ms: int = Form(ge=10, le=100),
) -> Response:
    """
    Enregistre les changements d'un rythme existant (F8).

    Hypothèses : les mêmes que pour enregistrer_nouveau_rythme.
    Retourne : une redirection vers la liste, la page avec une erreur, ou
    une erreur 404 si le rythme n'existe pas.
    """
    if trouver_rythme(id_rythme) is None:
        raise HTTPException(status_code=404, detail="Rythme introuvable")
    nom = nom.strip()
    frappes = sorted(set(frappes))
    texte_frappes = ",".join([str(position) for position in frappes])
    erreur = verifier_rythme(nom, bpm, nombre_mesures, frappes)
    if erreur != "":
        rythme = {
            "id": id_rythme,
            "nom": nom,
            "bpm": bpm,
            "nombre_mesures": nombre_mesures,
            "frappes": texte_frappes,
            "tolerance_ms": tolerance_ms,
        }
        return refuser_rythme(request, "Modifier le rythme", rythme, erreur)
    modifier_rythme(
        id_rythme, nom, bpm, nombre_mesures, texte_frappes, tolerance_ms
    )
    return RedirectResponse("/rythmes", status_code=303)


@app.post("/rythmes/{id_rythme}/supprimer")
def effacer_rythme(id_rythme: int) -> RedirectResponse:
    """
    Supprime un rythme (F8).

    Hypothèses : la base est préparée.
    Retourne : une redirection vers la liste des rythmes.
    """
    supprimer_rythme(id_rythme)
    return RedirectResponse("/rythmes", status_code=303)


@app.get("/journal", response_class=HTMLResponse)
def afficher_journal(request: Request) -> HTMLResponse:
    """
    Affiche le journal des événements, du plus récent au plus ancien.

    Hypothèses : le fichier journal.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML du journal.
    """
    return pages.TemplateResponse(
        request=request,
        name="journal.html",
        context={
            "titre": "Journal",
            "evenements": lire_journal(),
            "types": TYPES_EVENEMENT,
        },
    )


@app.get("/boite", response_class=HTMLResponse)
def afficher_boite(request: Request) -> HTMLResponse:
    """
    Affiche le statut de la boîte et le bouton pour l'ouvrir.

    Hypothèses : le fichier boite.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML de la boîte.
    """
    return pages.TemplateResponse(
        request=request,
        name="boite.html",
        context={"titre": "Boîte", "statut": lire_statut_boite()},
    )


@app.post("/boite/ouvrir")
def ouvrir_boite() -> RedirectResponse:
    """
    Provisoire : revient à la page de la boîte sans l'ouvrir.

    Hypothèses : aucune.
    Retourne : une redirection vers la page de la boîte, avec un message.
    """
    return RedirectResponse("/boite?info=demonstration", status_code=303)


@app.get("/parametres", response_class=HTMLResponse)
def afficher_parametres(request: Request) -> HTMLResponse:
    """
    Affiche la page des paramètres : profil, mot de passe et rythmes.

    Hypothèses : le fichier parametres.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML des paramètres.
    """
    return pages.TemplateResponse(
        request=request,
        name="parametres.html",
        context={"titre": "Paramètres", "parametres": lire_parametres()},
    )


@app.post("/parametres/profil")
@app.post("/parametres/mot-de-passe")
@app.post("/parametres/rythmes")
def changer_parametres() -> RedirectResponse:
    """
    Provisoire : revient aux paramètres sans rien enregistrer.

    Hypothèses : aucune, le contenu du formulaire n'est pas lu.
    Retourne : une redirection vers les paramètres, avec un message.
    """
    return RedirectResponse("/parametres?info=demonstration", status_code=303)


def lancer_site() -> None:
    """
    Prépare la base, puis lance le serveur uvicorn.

    L'adresse et le port viennent de la configuration.

    Hypothèses : le programme est lancé depuis la racine du dépôt.
    Retourne : rien.
    """
    preparer_base()
    uvicorn.run(app, host=ADRESSE_SITE, port=PORT_SITE)


if __name__ == "__main__":
    lancer_site()
