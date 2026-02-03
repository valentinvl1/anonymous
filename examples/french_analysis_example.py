"""
Exemple d'utilisation de Presidio pour le français avec spaCy fr_core_news_lg

Avant d'exécuter ce script, assurez-vous d'avoir installé :
1. pip install presidio-analyzer
2. pip install spacy
3. python -m spacy download fr_core_news_lg
"""

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider


def example_with_config_file():
    """
    Exemple utilisant le fichier de configuration français complet
    """
    from presidio_analyzer import AnalyzerEngineProvider

    # Charger l'analyzer avec la configuration française complète
    analyzer_engine_provider = AnalyzerEngineProvider(
        analyzer_engine_conf_file="presidio_analyzer/conf/french_analyzer_full.yaml"
    )
    analyzer = analyzer_engine_provider.create_engine()

    # Texte français à analyser
    texte = """
    Bonjour, je m'appelle Jean Dupont. J'habite au 15 rue de la République, 75001 Paris.
    Mon numéro de téléphone est le 06 12 34 56 78 et mon email est jean.dupont@example.fr.
    Mon numéro de sécurité sociale est 1 89 05 75 116 157 80.
    Le SIRET de mon entreprise est 732 829 320 00074.
    Mon IBAN est FR76 3000 6000 0112 3456 7890 189.
    Ma carte bancaire Visa se termine par 4539.
    """

    # Analyse
    results = analyzer.analyze(text=texte, language="fr")

    print("=== Résultats de l'analyse ===\n")
    for result in results:
        print(f"Type: {result.entity_type}")
        print(f"Texte: {texte[result.start:result.end]}")
        print(f"Score: {result.score}")
        print(f"Position: {result.start}-{result.end}")
        print("-" * 50)

    return results


def example_with_python_config():
    """
    Exemple en configurant directement en Python
    """
    # Configuration du moteur NLP spaCy pour le français
    configuration = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "fr", "model_name": "fr_core_news_lg"}],
    }

    # Créer le provider et l'engine NLP
    provider = NlpEngineProvider(nlp_configuration=configuration)
    nlp_engine = provider.create_engine()

    # Créer l'analyzer avec le moteur français
    analyzer = AnalyzerEngine(
        nlp_engine=nlp_engine,
        default_language="fr",
        supported_languages=["fr"]
    )

    # Texte à analyser
    texte = """
    Marie Curie est née le 7 novembre 1867 à Varsovie.
    Son email personnel était marie.curie@sorbonne.fr.
    Elle habitait à Paris, France.
    """

    # Analyse
    results = analyzer.analyze(text=texte, language="fr")

    print("=== Résultats de l'analyse (configuration Python) ===\n")
    for result in results:
        print(f"Type: {result.entity_type}")
        print(f"Texte: {texte[result.start:result.end]}")
        print(f"Score: {result.score}")
        print("-" * 50)

    return results


def example_with_custom_recognizers():
    """
    Exemple avec ajout de recognizers personnalisés en Python
    """
    from presidio_analyzer import PatternRecognizer, Pattern

    # Configuration du moteur NLP
    configuration = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "fr", "model_name": "fr_core_news_lg"}],
    }

    provider = NlpEngineProvider(nlp_configuration=configuration)
    nlp_engine = provider.create_engine()

    # Créer un recognizer personnalisé pour les numéros de téléphone français
    french_phone_recognizer = PatternRecognizer(
        supported_entity="FR_PHONE_NUMBER",
        name="FrenchPhoneRecognizer",
        supported_language="fr",
        patterns=[
            Pattern(
                name="french_phone_pattern",
                regex=r"(?:(?:\+|00)33[\s]?|0)[1-9](?:[\s.-]*\d){8}",
                score=0.8
            )
        ],
        context=["téléphone", "telephone", "tél", "tel", "mobile", "portable", "fixe"]
    )

    # Recognizer pour SIRET
    siret_recognizer = PatternRecognizer(
        supported_entity="FR_SIRET",
        name="FrenchSiretRecognizer",
        supported_language="fr",
        patterns=[
            Pattern(
                name="siret_pattern",
                regex=r"\b\d{3}[\s]?\d{3}[\s]?\d{3}[\s]?\d{5}\b",
                score=0.8
            )
        ],
        context=["siret", "entreprise", "société", "établissement"]
    )

    # Créer l'analyzer et ajouter les recognizers
    analyzer = AnalyzerEngine(
        nlp_engine=nlp_engine,
        default_language="fr",
        supported_languages=["fr"]
    )

    analyzer.registry.add_recognizer(french_phone_recognizer)
    analyzer.registry.add_recognizer(siret_recognizer)

    # Texte à analyser
    texte = """
    Pour toute question, contactez Pierre Martin au 06 98 76 54 32.
    Le SIRET de notre société est 732 829 320 00074.
    Nous sommes situés à Lyon.
    """

    # Analyse
    results = analyzer.analyze(text=texte, language="fr")

    print("=== Résultats avec recognizers personnalisés ===\n")
    for result in results:
        print(f"Type: {result.entity_type}")
        print(f"Texte: {texte[result.start:result.end]}")
        print(f"Score: {result.score}")
        print("-" * 50)

    return results


def example_cgv_analysis():
    """
    Exemple d'analyse d'un extrait de CGV (Conditions Générales de Vente)
    """
    from presidio_analyzer import AnalyzerEngineProvider

    # Charger l'analyzer avec la configuration française
    analyzer_engine_provider = AnalyzerEngineProvider(
        analyzer_engine_conf_file="presidio_analyzer/conf/french_analyzer_full.yaml"
    )
    analyzer = analyzer_engine_provider.create_engine()

    # Extrait de CGV typique
    cgv_text = """
    ARTICLE 5 - DONNÉES PERSONNELLES

    Conformément à la loi n° 78-17 du 6 janvier 1978 relative à l'informatique,
    aux fichiers et aux libertés, le traitement des données personnelles collectées
    sur le site www.example-shop.fr a fait l'objet d'une déclaration auprès de la CNIL.

    Les informations recueillies sont destinées à SOCIETE EXEMPLE, SARL au capital de 10 000 €,
    dont le siège social est situé au 123 Avenue des Champs-Élysées, 75008 Paris,
    immatriculée au RCS de Paris sous le numéro 849 123 456 00019 (SIRET).

    Pour toute demande relative à vos données personnelles, vous pouvez nous contacter :
    - Par email : contact@example-shop.fr
    - Par téléphone : 01 42 56 78 90
    - Par courrier : Service Client, 123 Avenue des Champs-Élysées, 75008 Paris

    Le responsable du traitement est Monsieur Jean-Pierre Dubois, joignable au 06 12 34 56 78.

    ARTICLE 6 - PROPRIÉTÉ INTELLECTUELLE

    Le site www.example-shop.fr est la propriété exclusive de la société EXEMPLE SAS,
    dont le numéro de TVA intracommunautaire est FR 32 849123456.
    """

    # Analyse des PII dans les CGV
    results = analyzer.analyze(text=cgv_text, language="fr")

    print("=== Analyse des CGV ===\n")
    print(f"Nombre total d'entités détectées : {len(results)}\n")

    # Regrouper par type
    entities_by_type = {}
    for result in results:
        entity_type = result.entity_type
        if entity_type not in entities_by_type:
            entities_by_type[entity_type] = []
        entities_by_type[entity_type].append({
            "text": cgv_text[result.start:result.end],
            "score": result.score
        })

    # Afficher par type
    for entity_type, entities in sorted(entities_by_type.items()):
        print(f"\n{entity_type} ({len(entities)} occurrences):")
        for entity in entities:
            print(f"  - {entity['text']} (score: {entity['score']:.2f})")

    return results


if __name__ == "__main__":
    print("\n" + "="*70)
    print("EXEMPLE 1 : Configuration depuis fichier YAML")
    print("="*70 + "\n")
    try:
        example_with_config_file()
    except Exception as e:
        print(f"Erreur : {e}")
        print("Assurez-vous d'avoir installé spaCy et téléchargé fr_core_news_lg")

    print("\n" + "="*70)
    print("EXEMPLE 2 : Configuration directe en Python")
    print("="*70 + "\n")
    try:
        example_with_python_config()
    except Exception as e:
        print(f"Erreur : {e}")

    print("\n" + "="*70)
    print("EXEMPLE 3 : Recognizers personnalisés en Python")
    print("="*70 + "\n")
    try:
        example_with_custom_recognizers()
    except Exception as e:
        print(f"Erreur : {e}")

    print("\n" + "="*70)
    print("EXEMPLE 4 : Analyse de CGV réelles")
    print("="*70 + "\n")
    try:
        example_cgv_analysis()
    except Exception as e:
        print(f"Erreur : {e}")
