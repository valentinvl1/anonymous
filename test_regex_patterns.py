#!/usr/bin/env python3
"""Direct regex pattern testing for FR_LEGAL_FORM and FR_CAPITAL."""

import re
import sys


# Patterns from french_recognizers.yaml
LEGAL_FORM_SAFE = r'\b(?:S\.?\s?A\.?\s?R\.?\s?L\.?|E\.?\s?U\.?\s?R\.?\s?L\.?|S\.?\s?A\.?\s?S\.?(?:\s?U\.?)?|S\.?\s?N\.?\s?C\.?|S\.?\s?C\.?\s?P\.?|S\.?\s?E\.?\s?L\.?(?:\s?A\.?)?(?:\s?S\.?|\s?U\.?\s?R\.?\s?L\.?|\s?A\.?\s?S\.?|\s?A\.?\s?F\.?\s?A\.?|\s?C\.?\s?A\.?)?|E\.?\s?A\.?\s?R\.?\s?L\.?|G\.?\s?A\.?\s?E\.?\s?C\.?|S\.?\s?C\.?\s?E\.?\s?A\.?|S\.?\s?C\.?\s?O\.?\s?[PI]\.?|S\.?\s?C\.?\s?I\.?\s?C\.?|G\.?\s?I\.?\s?E\.?)\b'
LEGAL_FORM_MEDIUM = r'\b(?:S\.?\s?C\.?\s?I\.?|E\.?\s?I\.?\s?R\.?\s?L\.?)\b'
LEGAL_FORM_AMBIGUOUS = r'\b(?:S\.?\s?A\.?|E\.?\s?I\.?)\b'

CAPITAL_PATTERN = r'(?:^|[,;.]\s*|\s)(?:au\s+capital(?:\s+social)?|capital(?:\s+social)?)\s*(?:de\s+|:\s*)?[\d\s,.]+\s*[kK]?\s*(?:€|EUR|euros?)(?=\s*[,;.\)]|$)'

# Regex flags (IGNORECASE + MULTILINE + DOTALL = 26)
FLAGS = re.IGNORECASE | re.MULTILINE | re.DOTALL


def test_legal_forms():
    """Test legal form patterns."""
    print("\n=== Testing FR_LEGAL_FORM Patterns ===\n")

    # Compile patterns
    pattern_safe = re.compile(LEGAL_FORM_SAFE, FLAGS)
    pattern_medium = re.compile(LEGAL_FORM_MEDIUM, FLAGS)
    pattern_ambiguous = re.compile(LEGAL_FORM_AMBIGUOUS, FLAGS)

    tests = [
        # (text, should_match, pattern_name, expected_match)
        ("La société SARL Dupont", True, "safe", "SARL"),
        ("Entreprise S.A.R.L. Martin", True, "safe", "S.A.R.L"),  # May match with or without final dot
        ("SAS TechCorp", True, "safe", "SAS"),
        ("SASU Innovation", True, "safe", "SASU"),
        ("SCI Les Tilleuls", True, "medium", "SCI"),
        ("EIRL Dupont", True, "medium", "EIRL"),
        ("SA Dupont", True, "ambiguous", "SA"),
        ("EI Martin", True, "ambiguous", "EI"),
        # Negative tests (should NOT match or will be filtered by score)
        ("Il a vendu sa maison", "ambiguous", "ambiguous", "sa"),  # Matches but low score
        ("sa voiture", "ambiguous", "ambiguous", "sa"),  # Matches but low score
    ]

    passed = 0
    failed = 0

    for text, should_match, pattern_type, expected in tests:
        if pattern_type == "safe":
            match = pattern_safe.search(text)
        elif pattern_type == "medium":
            match = pattern_medium.search(text)
        else:  # ambiguous
            match = pattern_ambiguous.search(text)

        if should_match == True:
            if match:
                matched_text = match.group()
                if expected.lower() in matched_text.lower():
                    print(f"✓ PASS: '{text}' → matched '{matched_text}' ({pattern_type})")
                    passed += 1
                else:
                    print(f"✗ FAIL: '{text}' → matched '{matched_text}', expected '{expected}'")
                    failed += 1
            else:
                print(f"✗ FAIL: '{text}' → no match (expected '{expected}')")
                failed += 1
        elif should_match == "ambiguous":
            # These match the pattern but would be filtered by score threshold
            if match:
                print(f"⚠ INFO: '{text}' → matched '{match.group()}' (will be filtered by score threshold)")
                passed += 1
            else:
                print(f"✗ FAIL: '{text}' → expected to match pattern (even though score is low)")
                failed += 1
        else:  # should NOT match
            if match:
                print(f"✗ FAIL: '{text}' → false positive: '{match.group()}'")
                failed += 1
            else:
                print(f"✓ PASS: '{text}' → correctly ignored")
                passed += 1

    print(f"\nLegal Forms: {passed} passed, {failed} failed")
    return failed == 0


def test_capital():
    """Test capital pattern."""
    print("\n=== Testing FR_CAPITAL Pattern ===\n")

    pattern = re.compile(CAPITAL_PATTERN, FLAGS)

    tests = [
        # (text, should_match)
        ("au capital de 760 €", True),
        ("au capital social de 1000 EUR", True),
        ("capital: 5000€", True),
        ("au capital de 150 k€", True),
        ("au capital de 1 000,00 €", True),
        (", au capital de 10000 EUR,", True),
        # Negative tests
        ("Le capital humain est notre force", False),
        ("Le capitalisme est un système", False),
        ("capital de cette banque", False),  # No currency
        ("investissement capital", False),
    ]

    passed = 0
    failed = 0

    for text, should_match in tests:
        match = pattern.search(text)

        if should_match:
            if match:
                print(f"✓ PASS: '{text}' → matched '{match.group().strip()}'")
                passed += 1
            else:
                print(f"✗ FAIL: '{text}' → no match")
                failed += 1
        else:
            if match:
                print(f"✗ FAIL: '{text}' → false positive: '{match.group()}'")
                failed += 1
            else:
                print(f"✓ PASS: '{text}' → correctly ignored")
                passed += 1

    print(f"\nCapital: {passed} passed, {failed} failed")
    return failed == 0


def test_combined():
    """Test combined scenarios."""
    print("\n=== Testing Combined Scenarios ===\n")

    legal_safe = re.compile(LEGAL_FORM_SAFE, FLAGS)
    legal_medium = re.compile(LEGAL_FORM_MEDIUM, FLAGS)
    legal_ambiguous = re.compile(LEGAL_FORM_AMBIGUOUS, FLAGS)
    capital = re.compile(CAPITAL_PATTERN, FLAGS)

    # Kbis case
    text_kbis = "SAS DUPONT, au capital social de 10 000 €, immatriculée au RCS de Paris"

    legal_matches = (
        legal_safe.findall(text_kbis) +
        legal_medium.findall(text_kbis) +
        legal_ambiguous.findall(text_kbis)
    )
    capital_matches = capital.findall(text_kbis)

    if legal_matches and capital_matches:
        print(f"✓ PASS: Kbis text detected both types")
        print(f"  Legal forms: {legal_matches}")
        print(f"  Capital: {capital_matches}")
        success1 = True
    else:
        print(f"✗ FAIL: Kbis text missing detections")
        print(f"  Legal forms: {legal_matches}")
        print(f"  Capital: {capital_matches}")
        success1 = False

    # Normal text (should have minimal matches)
    text_normal = "Il a vendu sa maison. Le capital humain est important."

    # Only ambiguous pattern will match "sa" but with low score
    ambiguous_matches = legal_ambiguous.findall(text_normal)
    capital_matches = capital.findall(text_normal)

    # Capital should NOT match (no currency symbol)
    if len(capital_matches) == 0:
        print(f"✓ PASS: Normal text has no capital matches")
        success2 = True
    else:
        print(f"✗ FAIL: Normal text has capital false positives: {capital_matches}")
        success2 = False

    # "sa" will match ambiguous pattern but would be filtered by threshold
    if ambiguous_matches:
        print(f"⚠ INFO: Normal text matched ambiguous pattern: {ambiguous_matches}")
        print(f"        (These would be filtered by score_threshold=0.5)")

    return success1 and success2


def main():
    """Run all tests."""
    print("=" * 70)
    print("Testing Regex Patterns for FR_LEGAL_FORM & FR_CAPITAL")
    print("=" * 70)

    success1 = test_legal_forms()
    success2 = test_capital()
    success3 = test_combined()

    print("\n" + "=" * 70)
    if success1 and success2 and success3:
        print("ALL REGEX PATTERN TESTS PASSED ✓")
        print("\nNote: Ambiguous patterns (SA, EI) will match 'sa', 'ei' etc.")
        print("      but will be filtered by score_threshold=0.5 in practice.")
        print("=" * 70)
        return 0
    else:
        print("SOME TESTS FAILED ✗")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
