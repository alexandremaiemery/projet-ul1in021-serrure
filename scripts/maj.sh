#!/usr/bin/env bash
set -eu

dossier_projet="/home/raspi/projet-ul1in021-serrure"
nom_service="serrure.service"

cd "$dossier_projet"

# Le Pi ne se met à jour que depuis main, la branche stable.
branche=$(git branch --show-current)
if [ "$branche" != "main" ]; then
    echo "Arrêt : la branche courante est '$branche', pas 'main'."
    exit 1
fi

echo "Récupération du code depuis GitHub..."
git pull --ff-only

# Installe les dépendances listées dans requirements.txt dans le .venv.
echo "Installation des dépendances..."
.venv/bin/pip install -r requirements.txt

if systemctl cat "$nom_service" > /dev/null 2>&1; then
    echo "Redémarrage du service $nom_service..."
    sudo systemctl restart "$nom_service"
    systemctl status "$nom_service" --no-pager
else
    echo "Service $nom_service introuvable : redémarrage ignoré."
fi
