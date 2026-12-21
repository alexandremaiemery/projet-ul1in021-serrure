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
Auteur : Alexandre MAI--EMERY
"""

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.configuration import (
    ADRESSE_SITE,
    DOSSIER_PAGES,
    DOSSIER_STATIQUE,
    PORT_SITE,
)

app = FastAPI(title="Serrure à frappes")
app.mount("/static", StaticFiles(directory=DOSSIER_STATIQUE), name="static")
pages = Jinja2Templates(directory=DOSSIER_PAGES)


@app.get("/", response_class=HTMLResponse)
def afficher_accueil(request: Request) -> HTMLResponse:
    """
    Affiche la page d'accueil du site.

    Hypothèses : le fichier accueil.html existe dans DOSSIER_PAGES.
    Retourne : la page HTML d'accueil.
    """
    return pages.TemplateResponse(
        request=request,
        name="accueil.html",
        context={"titre": "Accueil"},
    )


def lancer_site() -> None:
    """
    Lance le serveur uvicorn avec l'adresse et le port de la configuration.

    Hypothèses : le programme est lancé depuis la racine du dépôt.
    Retourne : rien.
    """
    uvicorn.run(app, host=ADRESSE_SITE, port=PORT_SITE)


if __name__ == "__main__":
    lancer_site()
