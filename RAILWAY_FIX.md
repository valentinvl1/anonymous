# 🔧 Fix pour l'erreur Railway "$PORT is not a valid integer"

## Problème

Railway affichait l'erreur suivante :
```
Error: Invalid value for '--port': '$PORT' is not a valid integer.
```

## Cause

La variable d'environnement `$PORT` n'était pas correctement interpolée dans la commande Docker `CMD`.

## Solution appliquée

### 1. Création d'un script entrypoint

**Fichier `entrypoint.sh`** créé :
```bash
#!/bin/bash
set -e

# Railway définit automatiquement la variable PORT
PORT=${PORT:-8000}

echo "🚀 Starting Presidio API on port $PORT..."

exec uvicorn app:app --host 0.0.0.0 --port "$PORT"
```

### 2. Modification du Dockerfile

**Avant** :
```dockerfile
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
```

**Après** :
```dockerfile
# Copier et rendre exécutable le script entrypoint
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Utiliser le script entrypoint
ENTRYPOINT ["/app/entrypoint.sh"]
```

### 3. Modification du railway.toml

**Avant** :
```toml
[deploy]
startCommand = "uvicorn app:app --host 0.0.0.0 --port $PORT"
```

**Après** :
```toml
[deploy]
# startCommand retiré - géré par l'ENTRYPOINT du Dockerfile
```

## Redéploiement sur Railway

### Option 1 : Re-déployer automatiquement

Si votre repository GitHub est déjà connecté à Railway :

```bash
# Dans le répertoire du projet
git add .
git commit -m "Fix: Correct PORT variable handling for Railway"
git push
```

Railway détectera le push et re-déploiera automatiquement.

### Option 2 : Re-déployer manuellement

1. Allez dans votre projet Railway
2. Cliquez sur **"Deployments"**
3. Cliquez sur **"Redeploy"** ou **"Deploy"**

## Vérification

Une fois le déploiement terminé :

```bash
# Remplacer par votre URL Railway
curl https://votre-app.up.railway.app/health
```

Vous devriez voir :
```json
{
  "status": "healthy",
  "analyzer": "ready",
  "anonymizer": "ready",
  "supported_languages": ["fr"]
}
```

## Pourquoi cette solution fonctionne ?

1. **Script bash explicite** : Le script `entrypoint.sh` est un script bash standard qui :
   - Lit la variable d'environnement `$PORT` correctement
   - Utilise une valeur par défaut si `PORT` n'est pas défini
   - Lance uvicorn avec le bon port

2. **ENTRYPOINT vs CMD** :
   - `ENTRYPOINT` est exécuté directement par Docker
   - Le script bash gère l'interpolation des variables d'environnement
   - Plus robuste et prévisible que `CMD ["sh", "-c", "..."]`

3. **Pas de conflit avec railway.toml** :
   - Le `startCommand` a été retiré de `railway.toml`
   - Tout est géré par le Dockerfile

## Fichiers modifiés

- ✅ `entrypoint.sh` (créé)
- ✅ `Dockerfile` (modifié)
- ✅ `railway.toml` (modifié)

## Test en local

Pour vérifier que tout fonctionne en local :

```bash
# Build l'image Docker
docker build -t presidio-test .

# Lancer avec un port personnalisé
docker run -p 9000:9000 -e PORT=9000 presidio-test

# Dans un autre terminal, tester
curl http://localhost:9000/health
```

## Alternative (si le problème persiste)

Si le problème persiste malgré ces modifications, vous pouvez aussi essayer de définir le port directement dans Railway :

1. Allez dans **Settings** → **Environment Variables**
2. Ajoutez : `PORT=8000`
3. Re-déployez

Mais normalement, Railway définit automatiquement `PORT` et la solution ci-dessus devrait fonctionner.

## Support

Si vous rencontrez toujours des problèmes :

1. Vérifiez les logs dans Railway (**Deployments** → votre déploiement → **Logs**)
2. Assurez-vous que tous les fichiers ont été bien poussés sur GitHub
3. Vérifiez que le build Docker se termine sans erreur

Le message dans les logs devrait maintenant afficher :
```
🚀 Starting Presidio API on port 8000...
```
