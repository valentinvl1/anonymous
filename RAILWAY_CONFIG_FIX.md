# 🔧 Fix pour l'erreur "No matching recognizers were found"

## Problème

L'application démarrait mais crashait avec :
```
❌ Erreur lors de l'initialisation de Presidio : No matching recognizers were found to serve the request.
ValueError: No matching recognizers were found to serve the request.
```

Et affichait :
```
- Langues supportées : ['en']
```

Au lieu de `['fr']`.

## Cause

Le chemin vers le fichier de configuration français était incorrect :
- **Chemin utilisé** : `presidio_analyzer/conf/french_analyzer_full.yaml`
- **Chemin réel dans le conteneur** : `presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml`

## Solution appliquée

### 1. Correction du chemin dans `app.py`

**Avant** :
```python
ANALYZER_CONF_FILE = os.environ.get(
    "ANALYZER_CONF_FILE",
    "presidio_analyzer/conf/french_analyzer_full.yaml"
)
```

**Après** :
```python
ANALYZER_CONF_FILE = os.environ.get(
    "ANALYZER_CONF_FILE",
    "presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml"
)
```

### 2. Amélioration de l'initialisation

L'application vérifie maintenant :
- ✅ Si le fichier de configuration existe
- ✅ Affiche le répertoire de travail en cas d'erreur
- ✅ Gère gracieusement les langues sans recognizers
- ✅ Affiche une stack trace complète pour le débogage

**Code ajouté** :
```python
# Vérifier que le fichier existe
if not os.path.exists(ANALYZER_CONF_FILE):
    print(f"⚠️  Fichier non trouvé : {ANALYZER_CONF_FILE}")
    print(f"   Répertoire : {os.getcwd()}")
    raise FileNotFoundError(...)

# Afficher les entités pour chaque langue
for lang in analyzer.supported_languages:
    try:
        entities = analyzer.get_supported_entities(language=lang)
        print(f"   - Entités pour '{lang}' : {len(entities)} types")
    except ValueError as e:
        print(f"   ⚠️  Aucun recognizer pour '{lang}'")
```

### 3. Mise à jour de `.env.example`

Le chemin par défaut a été corrigé pour refléter la structure réelle.

## Redéploiement

### Étape 1 : Commiter les changements

```bash
cd /Users/valentinlopes/Desktop/PROJETS/ELISE/presidio-main

git add app.py .env.example RAILWAY_CONFIG_FIX.md
git commit -m "Fix: Correct configuration file path for French analyzer"
git push
```

### Étape 2 : Railway redéploie automatiquement

Railway détectera le push et redéploiera. Surveillez les logs.

### Étape 3 : Vérifier les logs

Dans Railway, allez dans **Deployments** → sélectionnez le dernier déploiement → **View Logs**

**Logs attendus (✅ succès)** :
```
🚀 Starting Presidio API on port 8000...
🚀 Initialisation de Presidio avec la configuration : presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml
✅ Presidio initialisé avec succès
   - Langues supportées : ['fr']
   - Entités supportées pour 'fr' : 18 types
INFO:     Started server process [1]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Si erreur (❌)** :
```
⚠️  Fichier de configuration non trouvé : ...
   Répertoire de travail : /app
   Contenu du répertoire : [...]
```

### Étape 4 : Tester l'API

```bash
# Health check
curl https://votre-app.up.railway.app/health

# Devrait retourner :
{
  "status": "healthy",
  "analyzer": "ready",
  "anonymizer": "ready",
  "supported_languages": ["fr"]
}

# Test d'anonymisation
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Je m'\''appelle Jean Dupont, email: jean@example.fr",
    "language": "fr"
  }'
```

## Fichiers modifiés

| Fichier | Action | Description |
|---------|--------|-------------|
| `app.py` | ✅ Modifié | Chemin corrigé + meilleure gestion d'erreur |
| `.env.example` | ✅ Modifié | Chemin par défaut mis à jour |
| `RAILWAY_CONFIG_FIX.md` | ✅ Créé | Documentation du fix |

## Alternative : Définir manuellement dans Railway

Si vous préférez, vous pouvez aussi définir le chemin via une variable d'environnement dans Railway :

1. Allez dans **Settings** → **Variables**
2. Ajoutez :
   - **Nom** : `ANALYZER_CONF_FILE`
   - **Valeur** : `presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml`
3. Redéployez

Mais avec le fix appliqué dans `app.py`, ce n'est plus nécessaire.

## Vérifier la structure dans le conteneur (debug)

Si vous voulez vérifier la structure des fichiers dans le conteneur Railway :

1. Modifiez temporairement `app.py` pour ajouter :
```python
import os
print(f"Working directory: {os.getcwd()}")
print(f"Directory contents: {os.listdir('.')}")
if os.path.exists('presidio-analyzer'):
    print(f"presidio-analyzer contents: {os.listdir('presidio-analyzer')}")
```

2. Poussez et vérifiez les logs

3. Retirez le code de debug après vérification

## Structure attendue dans le conteneur

```
/app/
├── app.py
├── entrypoint.sh
├── requirements.txt
├── presidio-analyzer/
│   └── presidio_analyzer/
│       └── conf/
│           ├── french_analyzer_full.yaml      ← Configuration utilisée
│           ├── french_recognizers.yaml
│           ├── spacy_french.yaml
│           └── ... (autres fichiers)
└── ... (autres fichiers du projet)
```

## Erreurs courantes et solutions

### Erreur 1 : "FileNotFoundError: Configuration file not found"

**Cause** : Le fichier de configuration n'existe pas à l'emplacement spécifié

**Solutions** :
1. Vérifiez que les fichiers sont bien dans le repository GitHub
2. Vérifiez que `.dockerignore` n'exclut pas `presidio-analyzer/`
3. Vérifiez les logs pour voir le contenu du répertoire

### Erreur 2 : "supported_languages : ['en']" au lieu de "['fr']"

**Cause** : La configuration anglaise par défaut est chargée au lieu de la française

**Solution** : Vérifier le chemin du fichier de configuration (fix appliqué ci-dessus)

### Erreur 3 : "No matching recognizers were found"

**Cause** : Les recognizers ne sont pas chargés pour la langue demandée

**Solutions** :
1. Vérifier que `french_analyzer_full.yaml` contient bien `supported_languages: - fr`
2. Vérifier que les recognizers sont configurés avec `supported_languages` incluant `fr`
3. Vérifier que les fichiers YAML sont bien formés (indentation correcte)

## Support

Si le problème persiste après ces modifications :

1. **Vérifiez les logs Railway** pour le message exact
2. **Vérifiez que tous les fichiers ont été poussés** :
   ```bash
   git log --oneline -5
   git ls-files presidio-analyzer/presidio_analyzer/conf/
   ```
3. **Testez en local avec Docker** :
   ```bash
   docker build -t presidio-test .
   docker run -p 8000:8000 presidio-test
   curl http://localhost:8000/health
   ```

## Résumé des commandes

```bash
# 1. Commiter les changements
git add app.py .env.example RAILWAY_CONFIG_FIX.md
git commit -m "Fix: Correct configuration file path for French analyzer"

# 2. Pousser sur GitHub
git push

# 3. Attendre le déploiement Railway

# 4. Vérifier
curl https://votre-app.up.railway.app/health

# 5. Tester l'anonymisation
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{"text": "Jean Dupont habite à Paris", "language": "fr"}'
```

L'application devrait maintenant démarrer correctement et supporter le français ! 🎉
