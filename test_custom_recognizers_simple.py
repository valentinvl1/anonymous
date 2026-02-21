#!/usr/bin/env python3
"""Simple standalone test for FR_LEGAL_FORM and FR_CAPITAL recognizers."""

import sys
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider
from presidio_anonymizer import AnonymizerEngine


def test_fr_legal_form():
    """Test FR_LEGAL_FORM recognizer."""
    print("\n=== Testing FR_LEGAL_FORM ===")

    # Load analyzer with French recognizers
    provider = RecognizerRegistryProvider(
        conf_file="presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml"
    )
    registry = provider.create_registry()
    analyzer = AnalyzerEngine(registry=registry)

    tests = [
        ("La société SARL Dupont", True, "SARL"),
        ("Entreprise S.A.R.L. Martin", True, "S.A.R.L."),
        ("SAS TechCorp et SASU Innovation", True, "SAS"),
        ("Il a vendu sa maison", False, None),  # Should NOT match with threshold
        ("sa voiture est rouge", False, None),  # Should NOT match
        ("SCI Les Tilleuls au RCS", True, "SCI"),
    ]

    passed = 0
    failed = 0

    for text, should_detect, expected_entity in tests:
        results = analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )

        if should_detect:
            if len(results) > 0:
                detected = text[results[0].start:results[0].end]
                if expected_entity in detected:
                    print(f"✓ PASS: '{text}' → detected '{detected}'")
                    passed += 1
                else:
                    print(f"✗ FAIL: '{text}' → detected '{detected}', expected '{expected_entity}'")
                    failed += 1
            else:
                print(f"✗ FAIL: '{text}' → nothing detected (expected '{expected_entity}')")
                failed += 1
        else:
            if len(results) == 0:
                print(f"✓ PASS: '{text}' → correctly ignored")
                passed += 1
            else:
                print(f"✗ FAIL: '{text}' → false positive detected: {results}")
                failed += 1

    print(f"\nFR_LEGAL_FORM Results: {passed} passed, {failed} failed")
    return failed == 0


def test_fr_capital():
    """Test FR_CAPITAL recognizer."""
    print("\n=== Testing FR_CAPITAL ===")

    provider = RecognizerRegistryProvider(
        conf_file="presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml"
    )
    registry = provider.create_registry()
    analyzer = AnalyzerEngine(registry=registry)

    tests = [
        ("au capital de 760 €", True),
        ("au capital social de 1000 EUR", True),
        ("capital: 5000€", True),
        ("au capital de 150 k€", True),
        ("Le capital humain est notre force", False),  # Should NOT match
        ("Le capitalisme est un système", False),  # Should NOT match
        ("capital de cette banque", False),  # No currency symbol
    ]

    passed = 0
    failed = 0

    for text, should_detect in tests:
        results = analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )

        if should_detect:
            if len(results) > 0:
                print(f"✓ PASS: '{text}' → detected")
                passed += 1
            else:
                print(f"✗ FAIL: '{text}' → nothing detected")
                failed += 1
        else:
            if len(results) == 0:
                print(f"✓ PASS: '{text}' → correctly ignored")
                passed += 1
            else:
                print(f"✗ FAIL: '{text}' → false positive: {results}")
                failed += 1

    print(f"\nFR_CAPITAL Results: {passed} passed, {failed} failed")
    return failed == 0


def test_integration():
    """Test both recognizers together."""
    print("\n=== Integration Test ===")

    provider = RecognizerRegistryProvider(
        conf_file="presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml"
    )
    registry = provider.create_registry()
    analyzer = AnalyzerEngine(registry=registry)
    anonymizer = AnonymizerEngine()

    # Test 1: Kbis case
    text_kbis = "SAS DUPONT, au capital social de 10 000 €, immatriculée au RCS de Paris"
    results = analyzer.analyze(text=text_kbis, language="fr", score_threshold=0.5)

    entities = [r.entity_type for r in results]
    if "FR_LEGAL_FORM" in entities and "FR_CAPITAL" in entities:
        print(f"✓ PASS: Kbis text detected both entities")

        # Test anonymization
        anonymized = anonymizer.anonymize(text=text_kbis, analyzer_results=results)
        print(f"  Original:   {text_kbis}")
        print(f"  Anonymized: {anonymized.text}")
        success1 = True
    else:
        print(f"✗ FAIL: Kbis text missing entities. Found: {entities}")
        success1 = False

    # Test 2: Normal text (no detection)
    text_normal = "Il a vendu sa maison. Le capital humain est important."
    results = analyzer.analyze(text=text_normal, language="fr", score_threshold=0.5)

    custom_results = [r for r in results if r.entity_type in ["FR_LEGAL_FORM", "FR_CAPITAL"]]
    if len(custom_results) == 0:
        print(f"✓ PASS: Normal text has no false positives")
        success2 = True
    else:
        print(f"✗ FAIL: Normal text has false positives: {custom_results}")
        success2 = False

    # Test 3: Threshold demonstration
    text_ambig = "sa maison"
    results_no_threshold = analyzer.analyze(
        text=text_ambig, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.0
    )
    results_with_threshold = analyzer.analyze(
        text=text_ambig, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
    )

    if len(results_with_threshold) < len(results_no_threshold):
        print(f"✓ PASS: Threshold filters ambiguous detections")
        print(f"  Without threshold: {len(results_no_threshold)} detections")
        print(f"  With threshold=0.5: {len(results_with_threshold)} detections")
        success3 = True
    else:
        print(f"✗ FAIL: Threshold not working as expected")
        success3 = False

    return success1 and success2 and success3


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing French Custom Recognizers (FR_LEGAL_FORM & FR_CAPITAL)")
    print("=" * 60)

    try:
        success1 = test_fr_legal_form()
        success2 = test_fr_capital()
        success3 = test_integration()

        print("\n" + "=" * 60)
        if success1 and success2 and success3:
            print("ALL TESTS PASSED ✓")
            print("=" * 60)
            return 0
        else:
            print("SOME TESTS FAILED ✗")
            print("=" * 60)
            return 1
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
