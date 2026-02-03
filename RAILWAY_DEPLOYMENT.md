# Déploiement de Presidio sur Railway

Ce guide explique comment déployer l'API Presidio d'anonymisation de texte en français sur Railway.

## 📋 Prérequis

1. Un compte GitHub
2. Un compte Railway (gratuit pour commencer) : [railway.app](https://railway.app)
3. Ce repository Presidio avec les configurations françaises

## 🚀 Déploiement en 5 minutes

### Étape 1 : Préparer le repository GitHub

1. **Créer un nouveau repository GitHub** ou utiliser un existant

2. **Pousser le code Presidio sur GitHub** :

```bash
cd /Users/valentinlopes/Desktop/PROJETS/ELISE/presidio-main

# Initialiser git si ce n'est pas déjà fait
git init

# Ajouter tous les fichiers
git add .

# Commiter
git commit -m "Initial commit - Presidio French API"

# Ajouter votre remote GitHub
git remote add origin https://github.com/VOTRE_USERNAME/VOTRE_REPO.git

# Pousser sur GitHub
git push -u origin main
```

### Étape 2 : Créer un nouveau projet sur Railway

1. Allez sur [railway.app](https://railway.app) et connectez-vous
2. Cliquez sur **"New Project"**
3. Sélectionnez **"Deploy from GitHub repo"**
4. Autorisez Railway à accéder à vos repositories GitHub
5. Sélectionnez le repository Presidio que vous venez de créer
6. Railway détecte automatiquement le `Dockerfile` et commence le build

### Étape 3 : Configurer les variables d'environnement (optionnel)

Railway détecte automatiquement le `Dockerfile` et la variable `$PORT`. Vous pouvez ajouter des variables d'environnement personnalisées :

1. Dans votre projet Railway, allez dans **"Variables"**
2. Ajoutez une variable :
   - **Nom** : `ANALYZER_CONF_FILE`
   - **Valeur** : `presidio_analyzer/conf/french_analyzer_full.yaml`

> **Note** : Cette variable est déjà configurée par défaut dans `app.py`, donc cette étape est optionnelle.

### Étape 4 : Attendre le déploiement

1. Railway va :
   - Build l'image Docker (5-10 minutes la première fois)
   - Télécharger le modèle spaCy `fr_core_news_lg` (~500 MB)
   - Déployer l'application

2. Surveillez les logs dans l'onglet **"Deployments"**

3. Une fois déployé, Railway vous donne une URL publique (ex: `https://votre-app.up.railway.app`)

### Étape 5 : Tester l'API

1. **Accéder à la documentation interactive** :
   ```
   https://votre-app.up.railway.app/docs
   ```

2. **Tester le endpoint de santé** :
   ```bash
   curl https://votre-app.up.railway.app/health
   ```

3. **Tester l'anonymisation** :
   ```bash
   curl -X POST https://votre-app.up.railway.app/anonymize \
     -H "Content-Type: application/json" \
     -d '{
       "text": "Je m'\''appelle Jean Dupont, mon email est jean@example.fr et mon téléphone est 06 12 34 56 78.",
       "language": "fr"
     }'
   ```

## 📡 Endpoints de l'API

### 1. **GET /** - Page d'accueil
```bash
curl https://votre-app.up.railway.app/
```

### 2. **GET /health** - Vérification de santé
```bash
curl https://votre-app.up.railway.app/health
```

### 3. **GET /entities** - Liste des entités supportées
```bash
curl https://votre-app.up.railway.app/entities?language=fr
```

### 4. **POST /analyze** - Analyser sans anonymiser
Détecte les PII sans les masquer.

```bash
curl -X POST https://votre-app.up.railway.app/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Marie Curie habite au 15 rue de la République, 75001 Paris. Son email est marie@sorbonne.fr",
    "language": "fr",
    "score_threshold": 0.5
  }'
```

**Réponse** :
```json
{
  "entities": [
    {
      "entity_type": "PERSON",
      "start": 0,
      "end": 11,
      "score": 0.85,
      "text": "Marie Curie"
    },
    {
      "entity_type": "FR_ADDRESS",
      "start": 22,
      "end": 59,
      "score": 0.7,
      "text": "15 rue de la République, 75001 Paris"
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "start": 74,
      "end": 92,
      "score": 1.0,
      "text": "marie@sorbonne.fr"
    }
  ],
  "entity_count": 3
}
```

### 5. **POST /anonymize** - Anonymiser le texte
Détecte et anonymise les PII.

**Types d'anonymisation disponibles** :
- `replace` : Remplace par `<TYPE_ENTITE>` (par défaut)
- `mask` : Masque avec des `*`
- `redact` : Supprime le texte
- `hash` : Hash le texte
- `encrypt` : Chiffre le texte

**Exemple avec replacement (par défaut)** :
```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Je m'\''appelle Jean Dupont, mon numéro est 06 12 34 56 78 et mon email est jean.dupont@example.fr",
    "language": "fr",
    "anonymization_type": "replace"
  }'
```

**Réponse** :
```json
{
  "anonymized_text": "Je m'appelle <PERSON>, mon numéro est <FR_PHONE_NUMBER> et mon email est <EMAIL_ADDRESS>",
  "entities": [
    {
      "entity_type": "PERSON",
      "start": 13,
      "end": 24,
      "score": 0.85,
      "text": "Jean Dupont"
    },
    {
      "entity_type": "FR_PHONE_NUMBER",
      "start": 42,
      "end": 56,
      "score": 0.8,
      "text": "06 12 34 56 78"
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "start": 74,
      "end": 99,
      "score": 1.0,
      "text": "jean.dupont@example.fr"
    }
  ],
  "entity_count": 3
}
```

**Exemple avec masquage** :
```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Mon SIRET est 732 829 320 00074",
    "language": "fr",
    "anonymization_type": "mask",
    "mask_char": "*"
  }'
```

**Réponse** :
```json
{
  "anonymized_text": "Mon SIRET est *****************",
  "entities": [...],
  "entity_count": 1
}
```

**Exemple avec suppression** :
```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Contactez-moi au 06 12 34 56 78",
    "language": "fr",
    "anonymization_type": "redact"
  }'
```

**Réponse** :
```json
{
  "anonymized_text": "Contactez-moi au ",
  "entities": [...],
  "entity_count": 1
}
```

### 6. **POST /anonymize/simple** - Anonymisation simplifiée
Endpoint simplifié qui retourne uniquement le texte anonymisé.

```bash
curl -X POST "https://votre-app.up.railway.app/anonymize/simple?text=Jean%20Dupont%20habite%20%C3%A0%20Paris&language=fr"
```

## 🔧 Configuration avancée

### Changer le modèle spaCy

Pour utiliser le modèle transformers (plus précis mais plus lent) :

1. Modifier `Dockerfile` :
```dockerfile
# Remplacer
RUN python -m spacy download fr_core_news_lg

# Par
RUN python -m spacy download fr_dep_news_trf
```

2. Modifier `presidio_analyzer/conf/french_analyzer_full.yaml` :
```yaml
models:
  - lang_code: fr
    model_name: fr_dep_news_trf  # au lieu de fr_core_news_lg
```

3. Re-déployer sur Railway (push vers GitHub)

### Personnaliser les entités détectées

Pour ne détecter que certaines entités :

```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Jean Dupont habite à Paris, email: jean@example.fr",
    "language": "fr",
    "entities": ["PERSON", "EMAIL_ADDRESS"]
  }'
```

### Ajuster le seuil de confiance

Pour être plus ou moins strict :

```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Texte à analyser...",
    "language": "fr",
    "score_threshold": 0.7
  }'
```

- `score_threshold: 0.3` → Plus permissif (plus de détections, plus de faux positifs)
- `score_threshold: 0.7` → Plus strict (moins de détections, moins de faux positifs)

## 📊 Surveillance et logs

### Voir les logs en temps réel

Dans Railway :
1. Allez dans votre projet
2. Cliquez sur l'onglet **"Deployments"**
3. Sélectionnez le déploiement actuel
4. Les logs s'affichent en temps réel

### Métriques

Railway affiche automatiquement :
- Utilisation CPU
- Utilisation mémoire
- Nombre de requêtes
- Temps de réponse

## 💰 Coûts et limites

### Plan gratuit Railway (Starter)
- **$5 de crédit gratuit par mois**
- Suffisant pour ~500 000 secondes d'exécution
- Pas de carte de crédit nécessaire pour commencer

### Plan Pro Railway
- **$20/mois** avec $20 de crédit inclus
- Ressources illimitées
- Support prioritaire

### Optimisation des coûts
- L'image Docker fait ~2-3 GB à cause du modèle spaCy
- Railway facture principalement le temps d'exécution (CPU)
- Mise en veille automatique après inactivité (plan gratuit)

## 🔐 Sécurité

### Activer HTTPS
Railway active HTTPS automatiquement pour toutes les applications.

### Restreindre les origines CORS

Dans `app.py`, modifier :
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://votre-frontend.com"],  # Spécifier vos domaines
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)
```

### Ajouter une authentification

Pour sécuriser l'API avec une clé API :

1. Ajouter une variable d'environnement dans Railway :
   - **Nom** : `API_KEY`
   - **Valeur** : `votre_cle_secrete_tres_longue`

2. Modifier `app.py` pour vérifier la clé :
```python
from fastapi import Header, HTTPException

async def verify_api_key(x_api_key: str = Header(...)):
    expected_key = os.environ.get("API_KEY")
    if not expected_key or x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")

# Ajouter la dépendance aux endpoints
@app.post("/anonymize", dependencies=[Depends(verify_api_key)])
async def anonymize_text(request: AnonymizeRequest):
    # ...
```

3. Utiliser l'API avec la clé :
```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -H "X-API-Key: votre_cle_secrete_tres_longue" \
  -d '{"text": "..."}'
```

## 🐛 Dépannage

### Le build échoue

**Problème** : Erreur lors du téléchargement du modèle spaCy
```
ERROR: Could not find a version that satisfies the requirement fr_core_news_lg
```

**Solution** : Vérifier que le `Dockerfile` contient bien :
```dockerfile
RUN python -m spacy download fr_core_news_lg
```

### L'application crash au démarrage

**Problème** : Erreur `FileNotFoundError: [Errno 2] No such file or directory: 'presidio_analyzer/conf/french_analyzer_full.yaml'`

**Solution** : Vérifier que les fichiers de configuration sont bien présents dans le repository et non exclus par `.dockerignore`

### Timeout au démarrage

**Problème** : Railway indique un timeout après 300 secondes

**Solution** : Le modèle spaCy est volumineux. Augmenter le `healthcheckTimeout` dans `railway.toml` :
```toml
[deploy]
healthcheckTimeout = 600  # 10 minutes
```

### Mémoire insuffisante

**Problème** : `MemoryError` ou crash de l'application

**Solution** : Le modèle spaCy nécessite ~1-2 GB de RAM. Passer au plan Railway Pro ou utiliser un modèle plus léger (`fr_core_news_md` au lieu de `fr_core_news_lg`)

## 🚀 Aller plus loin

### Utiliser l'API dans votre application

**Python** :
```python
import requests

url = "https://votre-app.up.railway.app/anonymize"
payload = {
    "text": "Jean Dupont habite à Paris",
    "language": "fr"
}

response = requests.post(url, json=payload)
result = response.json()

print(result["anonymized_text"])
# Output: <PERSON> habite à <LOCATION>
```

**JavaScript** :
```javascript
const response = await fetch('https://votre-app.up.railway.app/anonymize', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'Jean Dupont habite à Paris',
    language: 'fr'
  })
});

const result = await response.json();
console.log(result.anonymized_text);
```

**cURL** :
```bash
curl -X POST https://votre-app.up.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -d @- <<'EOF'
{
  "text": "Données sensibles avec emails, téléphones, adresses...",
  "language": "fr",
  "anonymization_type": "replace"
}
EOF
```

### Mettre en place un domaine personnalisé

1. Dans Railway, allez dans **"Settings"**
2. Cliquez sur **"Domains"**
3. Ajoutez votre domaine personnalisé (ex: `api.votredomaine.com`)
4. Configurez les DNS selon les instructions Railway

### Activer le monitoring avancé

Intégrer avec des services comme :
- **Sentry** pour le tracking d'erreurs
- **Datadog** pour le monitoring
- **Posthog** pour l'analytics

## 📚 Ressources

- [Documentation Railway](https://docs.railway.app)
- [Documentation FastAPI](https://fastapi.tiangolo.com)
- [Documentation Presidio](https://microsoft.github.io/presidio/)
- [spaCy - Modèles français](https://spacy.io/models/fr)

## ✅ Checklist de déploiement

- [ ] Repository GitHub créé et code poussé
- [ ] Projet Railway créé et lié au repository
- [ ] Build réussi (vérifier les logs)
- [ ] Application déployée et accessible
- [ ] Test du endpoint `/health` réussi
- [ ] Test du endpoint `/anonymize` réussi
- [ ] Documentation interactive accessible (`/docs`)
- [ ] CORS configuré selon vos besoins
- [ ] (Optionnel) Authentification API configurée
- [ ] (Optionnel) Domaine personnalisé configuré
- [ ] (Optionnel) Monitoring configuré

Votre API Presidio est maintenant prête à anonymiser des données en français ! 🎉
