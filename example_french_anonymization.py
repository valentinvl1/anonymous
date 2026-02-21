#!/usr/bin/env python3
"""
Example script demonstrating FR_LEGAL_FORM and FR_CAPITAL recognizers.

This script shows how to use the new French custom recognizers for:
- FR_LEGAL_FORM: French company legal forms (SARL, SAS, SA, etc.)
- FR_CAPITAL: Capital social mentions (e.g., "au capital de 760 €")
"""

from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider
from presidio_anonymizer import AnonymizerEngine


def main():
    print("=" * 70)
    print("French Company Information Anonymization - Example")
    print("=" * 70)

    # Load analyzer with French recognizers
    print("\n1. Loading French recognizers...")
    provider = RecognizerRegistryProvider(
        conf_file="presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml"
    )
    registry = provider.create_registry()
    analyzer = AnalyzerEngine(registry=registry)
    anonymizer = AnonymizerEngine()
    print("   ✓ Loaded successfully")

    # Example texts
    examples = [
        {
            "name": "Extrait Kbis",
            "text": "SAS DUPONT, au capital social de 10 000 €, immatriculée au RCS de Paris sous le numéro 123 456 789.",
        },
        {
            "name": "Statuts de société",
            "text": "SARL TechCorp au capital de 5000 EUR située à Lyon.",
        },
        {
            "name": "Document commercial",
            "text": "L'entreprise S.A.R.L. Martin, capital: 15 k€, propose des services.",
        },
        {
            "name": "Texte normal (pas d'anonymisation)",
            "text": "Il a vendu sa maison. Le capital humain est important.",
        },
    ]

    print("\n2. Processing examples with score_threshold=0.5...\n")

    for i, example in enumerate(examples, 1):
        print(f"   Example {i}: {example['name']}")
        print(f"   Original:   {example['text']}")

        # Analyze with threshold to filter false positives
        results = analyzer.analyze(
            text=example["text"],
            language="fr",
            score_threshold=0.5  # CRITICAL: filters ambiguous matches
        )

        if results:
            # Show detected entities
            print(f"   Detected:   ", end="")
            for result in results:
                entity_text = example["text"][result.start:result.end]
                print(f"{result.entity_type}='{entity_text}' (score:{result.score:.2f}) ", end="")
            print()

            # Anonymize
            anonymized = anonymizer.anonymize(
                text=example["text"],
                analyzer_results=results
            )
            print(f"   Anonymized: {anonymized.text}")
        else:
            print(f"   Detected:   No PII detected")
            print(f"   Anonymized: {example['text']}")

        print()

    # Demonstrate threshold importance
    print("=" * 70)
    print("3. Demonstrating the importance of score_threshold=0.5")
    print("=" * 70)

    test_text = "Il a vendu sa maison"
    print(f"\n   Test text: '{test_text}'")

    # Without threshold
    results_no_threshold = analyzer.analyze(
        text=test_text,
        language="fr",
        entities=["FR_LEGAL_FORM"],
        score_threshold=0.0
    )
    print(f"   Without threshold (0.0): {len(results_no_threshold)} detections")
    for r in results_no_threshold:
        print(f"      - {r.entity_type}: '{test_text[r.start:r.end]}' (score: {r.score:.2f})")

    # With threshold
    results_with_threshold = analyzer.analyze(
        text=test_text,
        language="fr",
        entities=["FR_LEGAL_FORM"],
        score_threshold=0.5
    )
    print(f"   With threshold (0.5):    {len(results_with_threshold)} detections")

    print("\n   ✓ The threshold successfully filters out false positives!")

    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print("""
IMPORTANT: Always use score_threshold=0.5 or higher to avoid false positives!

Supported entities:
- FR_LEGAL_FORM: SARL, EURL, SAS, SASU, SA, SCI, EI, EIRL, and more
- FR_CAPITAL: Capital social mentions with amounts (€, EUR, k€)

Configuration file:
- presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml
    """)


if __name__ == "__main__":
    try:
        main()
    except ImportError as e:
        print(f"Error: {e}")
        print("\nPlease ensure presidio-analyzer and presidio-anonymizer are installed:")
        print("  pip install -e presidio-analyzer")
        print("  pip install presidio-anonymizer")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
