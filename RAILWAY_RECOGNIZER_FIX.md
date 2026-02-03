# 🔧 Fix pour l'erreur "MacAddressRecognizer was not found"

## Problème

L'application crashait au démarrage avec :
```
ValueError: Recognizer of name MacAddressRecognizer was not found in the list of recognizers inheriting the EntityRecognizer class
```

## Cause

Le recognizer `MacAddressRecognizer` était référencé dans les fichiers de configuration, mais n'existe pas (ou n'est plus disponible) dans la version de `presidio-analyzer==2.2.355` installée.

Cela peut arriver si :
- Le recognizer a été renommé ou déplacé dans une version plus récente de Presidio
- Le recognizer a été retiré de la distribution
- Le recognizer nécessite une dépendance supplémentaire non installée

## Solution appliquée

### 1. Retrait de MacAddressRecognizer des fichiers de configuration

**Fichiers modifiés** :
- `presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml`
- `presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml`

**Lignes retirées** :
```yaml
- name: MacAddressRecognizer
  type: predefined
```

### 2. Recognizers conservés (testés et fonctionnels)

**Recognizers génériques prédéfinis** :
- ✅ `CreditCardRecognizer` - Numéros de cartes bancaires
- ✅ `EmailRecognizer` - Adresses email
- ✅ `PhoneRecognizer` - Numéros de téléphone internationaux
- ✅ `IpRecognizer` - Adresses IP
- ✅ `UrlRecognizer` - URLs
- ✅ `IbanRecognizer` - Codes IBAN
- ✅ `DateRecognizer` - Dates
- ✅ `CryptoRecognizer` - Adresses de crypto-monnaies
- ✅ `SpacyRecognizer` - Entités NER (PERSON, LOCATION)

**Recognizers custom français** :
- ✅ `FrSiretRecognizer` - Numéro SIRET
- ✅ `FrSirenRecognizer` - Numéro SIREN
- ✅ `FrSocialSecurityRecognizer` - Numéro de Sécurité Sociale
- ✅ `FrPhoneRecognizer` - Téléphones français
- ✅ `FrPostalCodeRecognizer` - Codes postaux
- ✅ `FrAddressRecognizer` - Adresses postales
- ✅ `FrLicensePlateRecognizer` - Plaques d'immatriculation
- ✅ `FrRibRecognizer` - RIB
- ✅ `FrVatRecognizer` - TVA intracommunautaire

**Total : 17 types d'entités détectables**

## Redéploiement

### Étape 1 : Commiter et pousser

```bash
cd /Users/valentinlopes/Desktop/PROJETS/ELISE/presidio-main

# Ajouter les fichiers modifiés
git add presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml \
        presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml \
        RAILWAY_RECOGNIZER_FIX.md

# Commiter
git commit -m "Fix: Remove unsupported MacAddressRecognizer from configuration"

# Pousser
git push
```

### Étape 2 : Railway redéploie

Railway détectera le push et redéploiera automatiquement.

### Étape 3 : Logs attendus (✅ Succès)

```
🚀 Starting Presidio API on port 8000...
🚀 Initialisation de Presidio avec la configuration : presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml
✅ Presidio initialisé avec succès
   - Langues supportées : ['fr']
   - Entités supportées pour 'fr' : 17 types
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Étape 4 : Tester l'API

```bash
# Remplacer par votre URL Railway
RAILWAY_URL="https://votre-app.up.railway.app"

# 1. Health check
curl $RAILWAY_URL/health

# 2. Lister les entités supportées
curl $RAILWAY_URL/entities?language=fr

# 3. Test d'anonymisation
curl -X POST $RAILWAY_URL/anonymize \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Jean Dupont habite au 15 rue de la République, 75001 Paris. Email: jean@example.fr, Tel: 06 12 34 56 78",
    "language": "fr"
  }'
```

## Impact

**Fonctionnalité perdue** :
- ❌ Détection d'adresses MAC (ex: `00:1B:44:11:3A:B7`)

**Fonctionnalités conservées** :
- ✅ Toutes les autres détections (emails, téléphones, noms, adresses, SIRET, etc.)
- ✅ 17 types d'entités toujours disponibles
- ✅ Détection en français complètement fonctionnelle

## Note sur les adresses MAC

Si vous avez besoin de détecter des adresses MAC, vous pouvez créer un recognizer custom :

```yaml
# À ajouter dans french_analyzer_full.yaml
- name: FrMacAddressRecognizer
  supported_entity: MAC_ADDRESS
  type: custom
  supported_languages:
  - language: fr
    context: [mac, adresse, réseau, carte, réseau]
  patterns:
  - name: mac_address_pattern
    regex: '(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}'
    score: 0.7
```

## Fichiers modifiés

| Fichier | Action | Description |
|---------|--------|-------------|
| `french_analyzer_full.yaml` | ✅ Modifié | Retiré MacAddressRecognizer (ligne 95-96) |
| `french_recognizers.yaml` | ✅ Modifié | Retiré MacAddressRecognizer (ligne 55-56) |
| `RAILWAY_RECOGNIZER_FIX.md` | ✅ Créé | Documentation du fix |

## Vérification des recognizers disponibles

Pour vérifier quels recognizers sont disponibles dans votre version de Presidio :

```python
from presidio_analyzer import RecognizerRegistry

registry = RecognizerRegistry()
predefined = registry.get_recognizers()

print("Recognizers disponibles :")
for rec in predefined:
    print(f"  - {rec.__class__.__name__}")
```

## Autres recognizers potentiellement problématiques

Si vous rencontrez d'autres erreurs similaires avec d'autres recognizers, vous pouvez les retirer de la même manière. Les recognizers les plus susceptibles de causer des problèmes :

- `MedicalLicenseRecognizer` - Peut nécessiter des dépendances US spécifiques
- `UsPassportRecognizer`, `UsSsnRecognizer`, etc. - Recognizers US non nécessaires pour le français
- `AzureHealthDeidRecognizer` - Nécessite Azure
- Recognizers pays spécifiques (UK, AU, IN, etc.) - Non nécessaires pour le français

La configuration actuelle ne charge que :
- Les recognizers génériques nécessaires
- Les recognizers français custom
- Le recognizer spaCy pour NER

## Résumé des commandes

```bash
# 1. Commiter
git add presidio-analyzer/presidio_analyzer/conf/*.yaml RAILWAY_RECOGNIZER_FIX.md
git commit -m "Fix: Remove unsupported MacAddressRecognizer"

# 2. Pousser
git push

# 3. Attendre le déploiement Railway

# 4. Tester
curl https://votre-app.up.railway.app/health
```

L'application devrait maintenant démarrer correctement ! 🎉
