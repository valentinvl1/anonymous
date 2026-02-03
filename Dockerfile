# Utiliser Python 3.11 slim pour une image plus légère
FROM python:3.11-slim

# Variables d'environnement pour optimiser Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Définir le répertoire de travail
WORKDIR /app

# Installer les dépendances système nécessaires
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copier le fichier requirements et installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# IMPORTANT : Télécharger le modèle spaCy français au moment du build
# Cela inclut le modèle dans l'image Docker (pas de téléchargement au runtime)
RUN python -m spacy download fr_core_news_lg

# Copier tout le code de l'application
COPY . .

# Copier et rendre exécutable le script entrypoint
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Exposer le port (Railway utilisera la variable d'environnement $PORT)
EXPOSE 8000

# Utiliser le script entrypoint pour démarrer l'application
ENTRYPOINT ["/app/entrypoint.sh"]
