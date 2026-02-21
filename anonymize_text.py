#!/usr/bin/env python3
"""
Script simple pour anonymiser un texte avec Presidio
"""

import os
import sys

# Ajouter les chemins des modules Presidio
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'presidio-analyzer'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'presidio-anonymizer'))

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# Configuration
RECOGNIZERS_CONF_FILE = "presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml"

def anonymize_text(text, language="fr"):
    """
    Anonymise un texte en français

    Args:
        text: Le texte à anonymiser
        language: La langue du texte (par défaut "fr")

    Returns:
        Le texte anonymisé
    """
    print("🔧 Initialisation de Presidio...")

    # Vérifier que le fichier de configuration existe
    if not os.path.exists(RECOGNIZERS_CONF_FILE):
        raise FileNotFoundError(f"Fichier de configuration non trouvé : {RECOGNIZERS_CONF_FILE}")

    # Initialiser l'analyzer avec les recognizers français
    provider = RecognizerRegistryProvider(conf_file=RECOGNIZERS_CONF_FILE)
    registry = provider.create_recognizer_registry()

    # Initialiser le NLP engine pour le français
    nlp_configuration = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "fr", "model_name": "fr_core_news_lg"}]
    }
    nlp_engine = NlpEngineProvider(nlp_configuration=nlp_configuration).create_engine()

    analyzer = AnalyzerEngine(
        registry=registry,
        nlp_engine=nlp_engine,
        supported_languages=["fr"]
    )

    # Initialiser l'anonymizer
    anonymizer = AnonymizerEngine()

    print("✅ Presidio initialisé")
    print(f"📝 Analyse du texte ({len(text)} caractères)...")

    # Analyser le texte
    results = analyzer.analyze(text=text, language=language)

    print(f"🔍 {len(results)} entités détectées")

    # Afficher les entités détectées
    for i, result in enumerate(results, 1):
        entity_text = text[result.start:result.end]
        print(f"  {i}. {result.entity_type}: '{entity_text}' (score: {result.score:.2f})")

    # Configurer l'anonymisation
    operators = {}
    for entity_type in set(r.entity_type for r in results):
        operators[entity_type] = OperatorConfig("replace", {"new_value": f"<{entity_type}>"})

    # Anonymiser
    print("\n🔒 Anonymisation en cours...")
    anonymized_result = anonymizer.anonymize(
        text=text,
        analyzer_results=results,
        operators=operators
    )

    print("✅ Anonymisation terminée\n")

    return anonymized_result.text


if __name__ == "__main__":
    # Le texte à anonymiser
    text = """CONDITIONS GENERALES DE VENTE


                               LA DAME DU Web

                   SOCIETE A RESPONSABILITE LIMITEE (SARL)
                         AU CAPITAL DE 10 000 EUROS
    Siège social : 279 rue des écoles – 38410 vaulnaveys-le-haut – France
              REGISTRE DU COMMERCE ET DES SOCIÉTÉS DE GRENOBLE


                                            DATE DE MISE À JOUR : 26/01/2017

ARTICLE 1 : Dispositions générales

   1. Définitions

Chacun des termes mentionnés ci-dessous aura la  signification  donnée  dans
sa définition, et ce dans l'ensemble des conditions générales de vente :
    • La Dame du Web : la SARL La Dame du Web dont le siège social  est  279
      rue des Ecoles - 38410 Vaulnaveys-Le-Haut  (France),  et  ayant  comme
      SIRET le n°800 048 42300019.
    • Client : toute personne physique ou morale,  signataire  d'un  bon  de
      commande sous format papier ou électronique et accepté par La Dame  du
      Web.
    • Services  :  toute  prestation  de  création  de  sites  internet,"""

    try:
        anonymized = anonymize_text(text)

        print("=" * 80)
        print("TEXTE ANONYMISÉ:")
        print("=" * 80)
        print(anonymized)
        print("=" * 80)

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
