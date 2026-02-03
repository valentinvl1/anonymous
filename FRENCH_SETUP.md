# Configuration de Presidio pour le Français

Ce guide explique comment utiliser Microsoft Presidio pour détecter des informations personnellement identifiables (PII) dans des textes en français.

## Installation des dépendances

### 1. Installer Presidio

```bash
pip install presidio-analyzer presidio-anonymizer
```

### 2. Installer spaCy et le modèle français

```bash
pip install spacy
python -m spacy download fr_core_news_lg
```

**Note** : Le modèle `fr_core_news_lg` est recommandé pour un bon équilibre entre précision et performance. Pour une précision maximale, vous pouvez utiliser `fr_dep_news_trf` (basé sur transformers), mais il sera plus lent et plus gourmand en mémoire :

```bash
python -m spacy download fr_dep_news_trf
```

## Fichiers de configuration créés

Trois fichiers de configuration ont été créés pour supporter le français :

### 1. `presidio_analyzer/conf/spacy_french.yaml`

Configuration du moteur NLP spaCy pour le français avec le modèle `fr_core_news_lg`.

### 2. `presidio_analyzer/conf/french_recognizers.yaml`

Configuration des recognizers avec :
- Contexte français pour les recognizers génériques (email, téléphone, carte bancaire, etc.)
- Recognizers personnalisés pour les entités françaises spécifiques

### 3. `presidio_analyzer/conf/french_analyzer_full.yaml`

Configuration complète combinant le moteur NLP et les recognizers. **C'est le fichier principal à utiliser.**

## Entités françaises supportées

### Recognizers génériques (avec contexte français)
- `EMAIL_ADDRESS` - Adresses email
- `PHONE_NUMBER` - Numéros de téléphone internationaux
- `CREDIT_CARD` - Numéros de cartes bancaires
- `IBAN_CODE` - Codes IBAN
- `IP_ADDRESS` - Adresses IP
- `URL` - URLs
- `DATE_TIME` - Dates et heures
- `CRYPTO` - Adresses de crypto-monnaies

### Recognizers NER (Named Entity Recognition via spaCy)
- `PERSON` - Noms de personnes (ex: Jean Dupont, Marie Curie)
- `LOCATION` - Lieux, villes, pays (ex: Paris, France)
- `NRP` - Nationalités et groupes religieux/politiques
- `DATE_TIME` - Dates détectées par NER

### Recognizers spécifiques français (custom)
- `FR_SIRET` - Numéro SIRET (14 chiffres)
- `FR_SIREN` - Numéro SIREN (9 chiffres)
- `FR_SOCIAL_SECURITY` - Numéro de Sécurité Sociale (NIR - 15 chiffres)
- `FR_PHONE_NUMBER` - Numéros de téléphone français (formats multiples)
- `FR_POSTAL_CODE` - Codes postaux français (5 chiffres)
- `FR_ADDRESS` - Adresses postales françaises
- `FR_LICENSE_PLATE` - Plaques d'immatriculation (nouveau et ancien formats)
- `FR_RIB` - Relevé d'Identité Bancaire
- `FR_VAT_NUMBER` - Numéro de TVA intracommunautaire

## Utilisation

### Méthode 1 : Utiliser le fichier de configuration complet (recommandé)

```python
from presidio_analyzer import AnalyzerEngineProvider

# Charger l'analyzer avec la configuration française
analyzer_engine_provider = AnalyzerEngineProvider(
    analyzer_engine_conf_file="presidio_analyzer/conf/french_analyzer_full.yaml"
)
analyzer = analyzer_engine_provider.create_engine()

# Texte à analyser
texte = """
Bonjour, je m'appelle Jean Dupont.
Mon email est jean.dupont@example.fr.
Mon téléphone : 06 12 34 56 78
SIRET : 732 829 320 00074
"""

# Analyse
results = analyzer.analyze(text=texte, language="fr")

# Afficher les résultats
for result in results:
    print(f"{result.entity_type}: {texte[result.start:result.end]} (score: {result.score})")
```

### Méthode 2 : Configuration directe en Python

```python
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

# Configuration du moteur NLP
configuration = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "fr", "model_name": "fr_core_news_lg"}],
}

provider = NlpEngineProvider(nlp_configuration=configuration)
nlp_engine = provider.create_engine()

# Créer l'analyzer
analyzer = AnalyzerEngine(
    nlp_engine=nlp_engine,
    default_language="fr",
    supported_languages=["fr"]
)

# Analyser
results = analyzer.analyze(text="Marie Curie habite à Paris.", language="fr")
```

### Méthode 3 : Ajouter des recognizers personnalisés

```python
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_analyzer.nlp_engine import NlpEngineProvider

# Configuration NLP
configuration = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "fr", "model_name": "fr_core_news_lg"}],
}

provider = NlpEngineProvider(nlp_configuration=configuration)
nlp_engine = provider.create_engine()

# Créer analyzer
analyzer = AnalyzerEngine(nlp_engine=nlp_engine, default_language="fr")

# Ajouter un recognizer personnalisé
siret_recognizer = PatternRecognizer(
    supported_entity="FR_SIRET",
    patterns=[Pattern(
        name="siret_pattern",
        regex=r"\b\d{3}[\s]?\d{3}[\s]?\d{3}[\s]?\d{5}\b",
        score=0.8
    )],
    context=["siret", "entreprise", "société"]
)

analyzer.registry.add_recognizer(siret_recognizer)

# Analyser
results = analyzer.analyze(
    text="SIRET de l'entreprise : 732 829 320 00074",
    language="fr"
)
```

## Script d'exemple complet

Un script d'exemple complet est disponible dans `examples/french_analysis_example.py`. Il contient 4 exemples :

1. **Configuration depuis fichier YAML** - Utilise `french_analyzer_full.yaml`
2. **Configuration directe en Python** - Montre comment configurer sans fichier
3. **Recognizers personnalisés** - Ajoute des recognizers custom en Python
4. **Analyse de CGV** - Exemple réel d'analyse de Conditions Générales de Vente

Pour exécuter :

```bash
cd presidio-main
python examples/french_analysis_example.py
```

## Anonymisation

Une fois les PII détectés, vous pouvez les anonymiser avec `presidio-anonymizer` :

```python
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# Créer l'engine d'anonymisation
anonymizer = AnonymizerEngine()

# Anonymiser en remplaçant par des valeurs génériques
anonymized_result = anonymizer.anonymize(
    text=texte,
    analyzer_results=results
)

print(anonymized_result.text)
# Output: "Bonjour, je m'appelle <PERSON>. Mon email est <EMAIL_ADDRESS>..."

# Ou anonymiser avec des valeurs personnalisées
anonymized_result = anonymizer.anonymize(
    text=texte,
    analyzer_results=results,
    operators={
        "PERSON": OperatorConfig("replace", {"new_value": "[NOM REDACTÉ]"}),
        "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[EMAIL REDACTÉ]"}),
    }
)
```

## Ajustement du seuil de confiance

Par défaut, le `default_score_threshold` est fixé à `0.4` dans la configuration française. Vous pouvez l'ajuster selon vos besoins :

```python
# Dans french_analyzer_full.yaml, modifier :
default_score_threshold: 0.5  # Plus strict (moins de faux positifs)
# ou
default_score_threshold: 0.3  # Plus permissif (moins de faux négatifs)
```

Ou en Python :

```python
results = analyzer.analyze(
    text=texte,
    language="fr",
    score_threshold=0.5  # Seuil personnalisé
)
```

## Utilisation avec l'API REST

Si vous utilisez l'API REST Presidio (via Docker ou `app.py`), vous pouvez spécifier la configuration via des variables d'environnement :

```bash
export ANALYZER_CONF_FILE=presidio_analyzer/conf/french_analyzer_full.yaml
python app.py
```

Puis faire une requête :

```bash
curl -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Jean Dupont habite à Paris, son email est jean@example.fr",
    "language": "fr"
  }'
```

## Conseils pour améliorer la détection

### 1. Adapter les patterns regex
Si vous avez des formats spécifiques dans vos documents, adaptez les regex dans `french_recognizers.yaml` ou `french_analyzer_full.yaml`.

### 2. Enrichir le contexte
Ajoutez des mots-clés de contexte pertinents pour votre domaine dans la section `context` de chaque recognizer.

### 3. Utiliser un modèle NLP plus précis
Pour des applications critiques, utilisez `fr_dep_news_trf` au lieu de `fr_core_news_lg` :

```yaml
# Dans spacy_french.yaml ou french_analyzer_full.yaml
models:
  - lang_code: fr
    model_name: fr_dep_news_trf
```

### 4. Combiner plusieurs modèles
Pour des cas d'usage avancés, vous pouvez combiner spaCy avec Stanza ou des modèles Transformers de Hugging Face.

## Support multi-langue

Pour supporter à la fois français et anglais :

```python
configuration = {
    "nlp_engine_name": "spacy",
    "models": [
        {"lang_code": "fr", "model_name": "fr_core_news_lg"},
        {"lang_code": "en", "model_name": "en_core_web_lg"}
    ],
}

analyzer = AnalyzerEngine(
    nlp_engine=nlp_engine,
    supported_languages=["fr", "en"],
    default_language="fr"
)

# Analyser en français
results_fr = analyzer.analyze(text="Texte français...", language="fr")

# Analyser en anglais
results_en = analyzer.analyze(text="English text...", language="en")
```

## Ressources

- [Documentation officielle Presidio](https://microsoft.github.io/presidio/)
- [spaCy - Modèles français](https://spacy.io/models/fr)
- [Configuration personnalisée Presidio](https://microsoft.github.io/presidio/analyzer/customizing_presidio_analyzer/)
- [Créer des recognizers custom](https://microsoft.github.io/presidio/analyzer/adding_recognizers/)

## Limitations connues

1. **Adresses postales** : Le pattern d'adresse est basique et peut ne pas couvrir tous les formats d'adresses françaises complexes.
2. **Noms de famille composés** : Les noms avec traits d'union ou particules (ex: Jean-Pierre, de la Fontaine) sont généralement bien détectés par spaCy.
3. **Numéros de sécurité sociale** : Le pattern détecte le format standard (15 chiffres avec le premier chiffre entre 1-3, 7-8), mais peut avoir des faux positifs avec d'autres suites de 15 chiffres.
4. **SIRET/SIREN** : Ces patterns peuvent détecter d'autres suites de 9 ou 14 chiffres. Utilisez le contexte et le score pour filtrer.

## Contribuer

Pour améliorer la détection pour le français :

1. Testez sur vos propres données
2. Ajustez les patterns regex et les contextes
3. Partagez vos améliorations via des pull requests

## Licence

Ce travail est basé sur Microsoft Presidio, distribué sous licence MIT.
