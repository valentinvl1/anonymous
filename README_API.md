# 🔒 API Presidio - Anonymisation de texte en français

API REST pour détecter et anonymiser des données personnelles (PII) dans des textes en français, basée sur **Microsoft Presidio** et **spaCy fr_core_news_lg**.

Prête pour un déploiement sur **Railway** avec Docker.

---

## 🚀 Démarrage rapide

### Option 1 : Test en local

1. **Installer les dépendances** :
```bash
pip install -r requirements.txt
python -m spacy download fr_core_news_lg
```

2. **Lancer l'API** :
```bash
python app.py
# ou
uvicorn app:app --reload
```

3. **Tester automatiquement** :
```bash
python test_api_local.py
```

4. **Accéder à la documentation** :
```
http://localhost:8000/docs
```

### Option 2 : Déployer sur Railway

**Suivez le guide complet** : [`RAILWAY_DEPLOYMENT.md`](./RAILWAY_DEPLOYMENT.md)

**Résumé en 3 étapes** :
1. Pusher ce repository sur GitHub
2. Créer un nouveau projet Railway depuis GitHub
3. Railway détecte automatiquement le `Dockerfile` et déploie

---

## 📡 Endpoints de l'API

### 🔍 **POST /analyze**
Détecte les PII sans les anonymiser

**Exemple** :
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Jean Dupont habite à Paris, email: jean@example.fr",
    "language": "fr"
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
      "text": "Jean Dupont"
    },
    {
      "entity_type": "LOCATION",
      "start": 22,
      "end": 27,
      "score": 0.9,
      "text": "Paris"
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "start": 36,
      "end": 53,
      "score": 1.0,
      "text": "jean@example.fr"
    }
  ],
  "entity_count": 3
}
```

---

### 🔒 **POST /anonymize**
Détecte et anonymise les PII

**Exemple** :
```bash
curl -X POST http://localhost:8000/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Jean Dupont habite à Paris, email: jean@example.fr, tel: 06 12 34 56 78",
    "language": "fr",
    "anonymization_type": "replace"
  }'
```

**Réponse** :
```json
{
  "anonymized_text": "<PERSON> habite à <LOCATION>, email: <EMAIL_ADDRESS>, tel: <FR_PHONE_NUMBER>",
  "entities": [...],
  "entity_count": 4
}
```

**Types d'anonymisation disponibles** :
- `replace` : Remplace par `<TYPE>` (par défaut)
- `mask` : Masque avec `***`
- `redact` : Supprime le texte
- `hash` : Hash SHA256
- `encrypt` : Chiffre le texte

---

### 🧪 **POST /anonymize/simple**
Version simplifiée qui retourne uniquement le texte anonymisé

**Exemple** :
```bash
curl -X POST "http://localhost:8000/anonymize/simple?text=Jean%20Dupont&language=fr"
```

**Réponse** :
```json
{
  "anonymized_text": "<PERSON>",
  "original_length": 11,
  "anonymized_length": 8,
  "entities_found": 1
}
```

---

### 📋 **GET /entities**
Liste toutes les entités détectables

**Exemple** :
```bash
curl http://localhost:8000/entities?language=fr
```

**Réponse** :
```json
{
  "language": "fr",
  "entities": [
    "PERSON",
    "LOCATION",
    "EMAIL_ADDRESS",
    "FR_PHONE_NUMBER",
    "FR_SIRET",
    "FR_SIREN",
    "FR_SOCIAL_SECURITY",
    "FR_ADDRESS",
    "FR_POSTAL_CODE",
    "FR_LICENSE_PLATE",
    "FR_RIB",
    "FR_VAT_NUMBER",
    "CREDIT_CARD",
    "IBAN_CODE",
    "IP_ADDRESS",
    "URL",
    "DATE_TIME",
    "CRYPTO"
  ],
  "count": 18
}
```

---

### ❤️ **GET /health**
Vérification de l'état de l'API

```bash
curl http://localhost:8000/health
```

---

## 🎯 Entités détectées

### Entités génériques (avec contexte français)
| Entité | Description | Exemple |
|--------|-------------|---------|
| `EMAIL_ADDRESS` | Adresse email | jean@example.fr |
| `PHONE_NUMBER` | Téléphone international | +33612345678 |
| `CREDIT_CARD` | Carte bancaire | 4539 1234 5678 9012 |
| `IBAN_CODE` | Code IBAN | FR76 3000 6000 0112 3456 7890 189 |
| `IP_ADDRESS` | Adresse IP | 192.168.1.1 |
| `URL` | URL | https://example.com |
| `DATE_TIME` | Date/heure | 15/03/2024 |
| `CRYPTO` | Adresse crypto | 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa |

### Entités NER (via spaCy)
| Entité | Description | Exemple |
|--------|-------------|---------|
| `PERSON` | Nom de personne | Jean Dupont, Marie Curie |
| `LOCATION` | Lieu | Paris, France, Avenue des Champs-Élysées |

### Entités françaises spécifiques
| Entité | Description | Format | Exemple |
|--------|-------------|--------|---------|
| `FR_SIRET` | Numéro SIRET | 14 chiffres | 732 829 320 00074 |
| `FR_SIREN` | Numéro SIREN | 9 chiffres | 732 829 320 |
| `FR_SOCIAL_SECURITY` | Sécurité sociale (NIR) | 15 chiffres | 1 89 05 75 116 157 80 |
| `FR_PHONE_NUMBER` | Téléphone français | 0X XX XX XX XX | 06 12 34 56 78 |
| `FR_POSTAL_CODE` | Code postal | 5 chiffres | 75001 |
| `FR_ADDRESS` | Adresse postale | Rue + CP + Ville | 15 rue de la République, 75001 Paris |
| `FR_LICENSE_PLATE` | Plaque d'immatriculation | AA-123-AA | AB-123-CD |
| `FR_RIB` | Relevé d'Identité Bancaire | 23 chiffres | 30006 00001 12345678901 89 |
| `FR_VAT_NUMBER` | TVA intracommunautaire | FR + 11 caractères | FR 32 849123456 |

---

## 🛠️ Configuration

### Variables d'environnement

Créer un fichier `.env` (voir `.env.example`) :

```bash
# Port de l'application
PORT=8000

# Fichier de configuration Presidio
ANALYZER_CONF_FILE=presidio_analyzer/conf/french_analyzer_full.yaml

# Clé API (optionnel)
# API_KEY=votre_cle_secrete
```

### Ajuster le seuil de confiance

Par défaut : `0.4` (défini dans `french_analyzer_full.yaml`)

Pour changer :
```bash
curl -X POST http://localhost:8000/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "...",
    "language": "fr",
    "score_threshold": 0.7
  }'
```

- `0.3` : Plus permissif (plus de détections, plus de faux positifs)
- `0.7` : Plus strict (moins de détections, moins de faux négatifs)

### Filtrer les entités

Pour ne détecter que certaines entités :

```bash
curl -X POST http://localhost:8000/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "...",
    "language": "fr",
    "entities": ["PERSON", "EMAIL_ADDRESS", "FR_PHONE_NUMBER"]
  }'
```

---

## 📁 Structure du projet

```
presidio-main/
├── app.py                           # API FastAPI principale
├── Dockerfile                       # Configuration Docker avec spaCy
├── requirements.txt                 # Dépendances Python
├── railway.toml                     # Configuration Railway
├── .dockerignore                    # Fichiers exclus du build Docker
├── .env.example                     # Exemple de variables d'environnement
│
├── presidio_analyzer/
│   └── conf/
│       ├── spacy_french.yaml        # Config NLP spaCy français
│       ├── french_recognizers.yaml  # Recognizers avec contexte français
│       └── french_analyzer_full.yaml # Config complète (UTILISÉE PAR DÉFAUT)
│
├── examples/
│   └── french_analysis_example.py   # Exemples d'utilisation Python
│
├── test_api_local.py                # Script de test automatique
├── RAILWAY_DEPLOYMENT.md            # Guide complet de déploiement Railway
├── FRENCH_SETUP.md                  # Configuration française détaillée
└── README_API.md                    # Ce fichier
```

---

## 🧪 Tests

### Test automatique complet

```bash
python test_api_local.py
```

Ce script :
1. ✅ Vérifie les dépendances
2. 🚀 Lance le serveur FastAPI
3. 🧪 Exécute 7 tests automatiques
4. 📊 Affiche les résultats

### Test manuel avec cURL

```bash
# 1. Health check
curl http://localhost:8000/health

# 2. Lister les entités
curl http://localhost:8000/entities?language=fr

# 3. Analyser un texte
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Jean Dupont habite à Paris", "language": "fr"}'

# 4. Anonymiser un texte
curl -X POST http://localhost:8000/anonymize \
  -H "Content-Type: application/json" \
  -d '{"text": "Contact: jean@example.fr, tel: 06 12 34 56 78", "language": "fr"}'
```

### Test avec Python

```python
import requests

url = "http://localhost:8000/anonymize"
payload = {
    "text": "Marie Curie habite au 15 rue de la République, 75001 Paris",
    "language": "fr",
    "anonymization_type": "replace"
}

response = requests.post(url, json=payload)
result = response.json()

print(result["anonymized_text"])
# Output: <PERSON> habite au <FR_ADDRESS>
```

---

## 🐳 Docker

### Build l'image

```bash
docker build -t presidio-french-api .
```

### Lancer le conteneur

```bash
docker run -p 8000:8000 presidio-french-api
```

### Utiliser Docker Compose

Créer un `docker-compose.yml` :

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANALYZER_CONF_FILE=presidio_analyzer/conf/french_analyzer_full.yaml
    restart: unless-stopped
```

Lancer :
```bash
docker-compose up
```

---

## 🚀 Déploiement en production

### Railway (recommandé)

**Guide complet** : [`RAILWAY_DEPLOYMENT.md`](./RAILWAY_DEPLOYMENT.md)

**Avantages** :
- ✅ Déploiement en 5 minutes
- ✅ HTTPS automatique
- ✅ Scaling automatique
- ✅ $5 gratuit/mois

### Autres plateformes

L'API peut aussi être déployée sur :
- **Render** : Similaire à Railway
- **Google Cloud Run** : Serverless, scaling automatique
- **AWS ECS/Fargate** : Plus de contrôle
- **Azure Container Instances** : Intégration Microsoft
- **DigitalOcean App Platform** : Simple et abordable

---

## 🔐 Sécurité

### Ajouter une authentification API

1. **Définir une clé API** dans Railway :
   - Variable : `API_KEY`
   - Valeur : `votre_cle_tres_longue_et_aleatoire`

2. **Modifier `app.py`** pour vérifier la clé :

```python
from fastapi import Header, HTTPException, Depends

async def verify_api_key(x_api_key: str = Header(...)):
    expected = os.environ.get("API_KEY")
    if not expected or x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid API key")

@app.post("/anonymize", dependencies=[Depends(verify_api_key)])
async def anonymize_text(request: AnonymizeRequest):
    # ...
```

3. **Utiliser l'API avec la clé** :

```bash
curl -X POST https://votre-app.railway.app/anonymize \
  -H "Content-Type: application/json" \
  -H "X-API-Key: votre_cle_tres_longue_et_aleatoire" \
  -d '{"text": "..."}'
```

### Configurer CORS

Dans `app.py`, restreindre les origines :

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://votre-frontend.com"],  # Domaines autorisés
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)
```

---

## 📊 Performances

### Temps de réponse typiques

| Opération | Temps (local) | Temps (Railway) |
|-----------|---------------|-----------------|
| Texte court (1 phrase) | ~100ms | ~200ms |
| Texte moyen (1 paragraphe) | ~200ms | ~400ms |
| Texte long (CGV, 2-3 pages) | ~500ms | ~1s |

### Ressources

| Ressource | Utilisation |
|-----------|-------------|
| **Mémoire** | ~1.5-2 GB (modèle spaCy chargé) |
| **CPU** | ~0.5-1 core par requête |
| **Disque** | ~2-3 GB (image Docker) |

### Optimisation

Pour améliorer les performances :
- Utiliser `fr_core_news_md` au lieu de `fr_core_news_lg` (plus léger, un peu moins précis)
- Activer le cache HTTP (pas implémenté par défaut)
- Utiliser un load balancer pour distribuer les requêtes

---

## 🤝 Contribution

Vous pouvez améliorer ce projet en :

1. **Ajoutant de nouvelles entités françaises** dans `french_recognizers.yaml`
2. **Améliorant les regex** pour les entités existantes
3. **Ajoutant du contexte** (mots-clés) pour améliorer la détection
4. **Testant sur vos données** et remontant les faux positifs/négatifs

---

## 📚 Documentation

- **[RAILWAY_DEPLOYMENT.md](./RAILWAY_DEPLOYMENT.md)** - Guide complet de déploiement sur Railway
- **[FRENCH_SETUP.md](./FRENCH_SETUP.md)** - Configuration française détaillée de Presidio
- **[Documentation Presidio](https://microsoft.github.io/presidio/)** - Documentation officielle
- **[Documentation FastAPI](https://fastapi.tiangolo.com)** - Documentation FastAPI
- **[spaCy - Modèles français](https://spacy.io/models/fr)** - Modèles NLP français

---

## 📝 Licence

Ce projet utilise Microsoft Presidio (licence MIT) et est fourni tel quel sans garantie.

---

## ✅ Checklist avant déploiement

- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Modèle spaCy téléchargé (`python -m spacy download fr_core_news_lg`)
- [ ] Tests locaux réussis (`python test_api_local.py`)
- [ ] Configuration française testée
- [ ] Repository GitHub créé et code poussé
- [ ] Projet Railway créé
- [ ] Variables d'environnement configurées (si nécessaire)
- [ ] CORS configuré selon vos besoins
- [ ] Documentation `/docs` accessible
- [ ] API testée sur Railway

---

## 🎉 Prêt à déployer !

Votre API Presidio est maintenant prête à être déployée sur Railway pour anonymiser des données en français.

**Pour toute question** : Consultez `RAILWAY_DEPLOYMENT.md` pour un guide pas à pas complet.
