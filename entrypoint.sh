#!/bin/bash
set -e

# Railway définit automatiquement la variable PORT
# Si PORT n'est pas défini, utiliser 8000 par défaut
PORT=${PORT:-8000}

echo "🚀 Starting Presidio API on port $PORT..."

# Lancer uvicorn avec le port correct
exec uvicorn app:app --host 0.0.0.0 --port "$PORT"
