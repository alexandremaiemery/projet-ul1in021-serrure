"""
Application web FastAPI de la serrure à frappes.

Description : crée l'application, branche le dossier des fichiers statiques
et celui des pages HTML, puis déclare les routes. N'utilise jamais le
matériel : l'échange avec le programme de la serrure passera par la base
SQLite.
Branchement : aucun.
Lancement : python -m src.site_web.application (depuis la racine du dépôt)
Résultat attendu : le site répond sur http://127.0.0.1:8000/
Documentation : https://fastapi.tiangolo.com/advanced/templates/
Auteurs : Alexandre MAI--EMERY (squelette), Wojciech LYSZKOWSKI-ZACHAREK
(pages)
"""

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.configuration import (
    ADRESSE_SITE,
    DOSSIER_PAGES,
    DOSSIER_STATIQUE,
    PORT_SITE,
)
from src.site_web.donnees_fictives import (
    CRITERES_TRI,
    TYPES_EVENEMENT,
    creer_rythme_vide,
    lire_compte,
    lire_journal,
    lire_parametres,
    lire_statut_boite,
    lister_rythmes,
    trouver_rythme,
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
def afficher_connexion(request: Request) -> HTMLResponse:
    """
    Affiche la page de connexion, première page du site.

    Hypothèses : le fichier index.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML de connexion.
    """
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
def afficher_premier_lancement(request: Request) -> HTMLResponse:
    """
    Affiche la page de création du compte super-administrateur.

    Provisoire : la page s'ouvre toujours. Elle ne devra s'ouvrir que si
    aucun compte n'existe.

    Hypothèses : le fichier premier_lancement.html existe dans
    DOSSIER_PAGES.
    Retourne : la page HTML du premier lancement.
    """
    return pages.TemplateResponse(
        request=request,
        name="premier_lancement.html",
        context={"titre": "Premier lancement"},
    )


@app.post("/premier-lancement")
def creer_compte() -> RedirectResponse:
    """
    Provisoire : ouvre la page principale sans créer de compte.

    Hypothèses : aucune, le contenu du formulaire n'est pas lu.
    Retourne : une redirection vers la page principale, avec un message.
    """
    return RedirectResponse("/rythmes?info=demonstration", status_code=303)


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


@app.post("/rythmes/nouveau")
@app.post("/rythmes/{id_rythme}/modifier")
@app.post("/rythmes/{id_rythme}/supprimer")
def changer_rythmes() -> RedirectResponse:
    """
    Provisoire : revient à la liste sans rien enregistrer ni supprimer.

    Hypothèses : aucune, le contenu du formulaire n'est pas lu.
    Retourne : une redirection vers la page principale, avec un message.
    """
    return RedirectResponse("/rythmes?info=demonstration", status_code=303)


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
    Lance le serveur uvicorn avec l'adresse et le port de la configuration.

    Hypothèses : le programme est lancé depuis la racine du dépôt.
    Retourne : rien.
    """
    uvicorn.run(app, host=ADRESSE_SITE, port=PORT_SITE)


if __name__ == "__main__":
    lancer_site()
