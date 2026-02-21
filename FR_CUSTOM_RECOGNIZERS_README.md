# French Custom Recognizers: FR_LEGAL_FORM & FR_CAPITAL

Documentation for the French company information recognizers added to Presidio.

## Overview

Two new custom recognizers have been added to detect and anonymize French company information:

1. **FR_LEGAL_FORM**: Detects French company legal forms (SARL, SAS, SA, SCI, etc.)
2. **FR_CAPITAL**: Detects company capital declarations ("au capital de X €")

## Supported Legal Forms

### Safe Patterns (Score: 0.75)
Forms with low false positive risk:
- SARL / S.A.R.L. (Société à Responsabilité Limitée)
- EURL / E.U.R.L. (Entreprise Unipersonnelle à Responsabilité Limitée)
- SAS / S.A.S. (Société par Actions Simplifiée)
- SASU / S.A.S.U. (Société par Actions Simplifiée Unipersonnelle)
- SNC (Société en Nom Collectif)
- SCP (Société Civile Professionnelle)
- SEL, SELAS, SELURL, SELAFA, SELCA (Société d'Exercice Libéral)
- EARL (Exploitation Agricole à Responsabilité Limitée)
- GAEC (Groupement Agricole d'Exploitation en Commun)
- SCEA (Société Civile d'Exploitation Agricole)
- SCOP, SCIC (Société Coopérative)
- GIE (Groupement d'Intérêt Économique)

### Medium Ambiguity Patterns (Score: 0.60)
- SCI / S.C.I. (Société Civile Immobilière)
- EIRL / E.I.R.L. (Entreprise Individuelle à Responsabilité Limitée)

### High Ambiguity Patterns (Score: 0.30)
Forms that could match common words:
- SA / S.A. (Société Anonyme)
- EI / E.I. (Entreprise Individuelle)

⚠️ **Note**: SA and EI have very low scores (0.30) because "sa" is a common French possessive adjective. These will be filtered out by the recommended `score_threshold=0.5` unless context words are present.

## Capital Pattern Detection

Detects capital declarations with variations:
- "au capital de 760 €"
- "au capital social de 1000 EUR"
- "capital: 5000€"
- "capital de 150 k€" or "150 K€"
- "au capital social: 25,000 euros"

Formats supported:
- Currency symbols: €, EUR, euro, euros
- Thousands: k€, K€
- Number formatting: spaces, commas, dots (1 000,00 € or 10.000 EUR)

## Usage

### Basic Example

```python
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider
from presidio_anonymizer import AnonymizerEngine

# Load French recognizers
provider = RecognizerRegistryProvider(
    conf_file="presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml"
)
registry = provider.create_registry()
analyzer = AnalyzerEngine(registry=registry)
anonymizer = AnonymizerEngine()

# Analyze text
text = "SARL Dupont au capital de 760 € située à Paris"
results = analyzer.analyze(
    text=text,
    language="fr",
    score_threshold=0.5  # CRITICAL: prevents false positives!
)

# Anonymize
anonymized = anonymizer.anonymize(text=text, analyzer_results=results)
print(anonymized.text)
# Output: "<FR_LEGAL_FORM> Dupont <FR_CAPITAL> située à <LOCATION>"
```

### Kbis Document Example

```python
text_kbis = "SAS DUPONT, au capital social de 10 000 €, immatriculée au RCS de Paris"
results = analyzer.analyze(text=text_kbis, language="fr", score_threshold=0.5)

# Detects both FR_LEGAL_FORM and FR_CAPITAL
anonymized = anonymizer.anonymize(text=text_kbis, analyzer_results=results)
print(anonymized.text)
# Output: "<FR_LEGAL_FORM> DUPONT, <FR_CAPITAL>, immatriculée au <LOCATION> de Paris"
```

## Critical Configuration

### ⚠️ ALWAYS Use score_threshold=0.5

**REQUIRED**: To avoid false positives (especially "sa" matching SA), always use:

```python
results = analyzer.analyze(
    text=text,
    language="fr",
    score_threshold=0.5  # Mandatory!
)
```

Without this threshold:
- ❌ "sa maison" will be detected as SA (score: 0.30)
- ❌ "ei bien" could be detected as EI (score: 0.30)

With threshold=0.5:
- ✅ "sa maison" is filtered out (score 0.30 < 0.5)
- ✅ "SA Dupont" near "RCS" is detected (score boosted to ~0.6 by context)

### Context Words

The recognizers use context words to boost confidence:
- **Legal forms**: société, entreprise, RCS, capital, siret, siren, kbis, greffe
- **Capital**: capital, social, société, euros, EUR, RCS

When these words appear near a match, the score is increased.

## Testing

### Run Regex Pattern Tests

```bash
python test_regex_patterns.py
```

Tests all patterns directly without needing Presidio environment.

### Run Integration Tests

```bash
python example_french_anonymization.py
```

Demonstrates full anonymization workflow with realistic examples.

### Run pytest Tests

```bash
cd presidio-analyzer
python -m pytest tests/test_fr_custom_recognizers.py -v
```

## Configuration Files

### Main Configuration
`presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml`

Contains all French recognizer definitions, including the new FR_LEGAL_FORM and FR_CAPITAL.

### Pattern Structure

```yaml
- name: FrLegalFormRecognizer
  supported_entity: FR_LEGAL_FORM
  type: custom
  supported_languages:
  - language: fr
    context: [société, entreprise, RCS, ...]
  patterns:
  - name: fr_legal_form_safe
    regex: '\b(?:S\.?\s?A\.?\s?R\.?\s?L\.?|...)\b'
    score: 0.75
```

## Known Limitations

1. **Ambiguous Forms**: SA and EI will match "sa" and "ei" in text
   - **Mitigation**: Use score_threshold=0.5 (filters to 0.30 score)
   - **Mitigation**: Context words boost score when near company terms

2. **Capital Phrase**: Captures segment "au capital de X €", not entire clause
   - Example: "SARL X, au capital de 760 €, située..." → captures only capital segment
   - For full clause masking, custom post-processing would be needed

3. **Rare Legal Forms**: Very uncommon forms may not be detected
   - Current coverage: ~15 most common French legal forms
   - Extensible by adding patterns to YAML

4. **Non-Standard Capital Mentions**: Informal references without "capital" keyword
   - Example: "dotée de 10000 euros" → NOT detected
   - Pattern requires "capital" keyword + amount + currency

## Troubleshooting

### "sa" is being detected as SA

**Problem**: You're not using `score_threshold=0.5`

**Solution**:
```python
# Wrong
results = analyzer.analyze(text=text, language="fr")

# Correct
results = analyzer.analyze(text=text, language="fr", score_threshold=0.5)
```

### Legal form not detected

**Check**:
1. Is it in the supported forms list? (see above)
2. Are you using `score_threshold=0.5`? (may filter legitimate matches)
3. For SA/EI: Are context words present? (needed for score boost)

**Solution**:
- Lower threshold to 0.3 to see all matches: `score_threshold=0.3`
- Add more context words to the configuration

### Capital not detected

**Check**:
1. Does it contain "capital" keyword?
2. Does it have a currency symbol (€, EUR, euro)?
3. Is the amount format standard?

**Examples that work**:
- ✅ "au capital de 1000 €"
- ✅ "capital: 5000 EUR"
- ✅ "capital social de 10 k€"

**Examples that DON'T work**:
- ❌ "capital humain" (no currency)
- ❌ "dotée de 1000 €" (no "capital" keyword)

## Contributing

To add new legal forms:

1. Edit `presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml`
2. Add pattern to appropriate section (safe/medium/ambiguous)
3. Test with `python test_regex_patterns.py`
4. Submit PR with test cases

## Files Modified/Created

- ✏️ `presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml` (modified)
- ✨ `presidio-analyzer/tests/test_fr_custom_recognizers.py` (created)
- ✨ `test_regex_patterns.py` (created)
- ✨ `example_french_anonymization.py` (created)
- ✨ `FR_CUSTOM_RECOGNIZERS_README.md` (this file)

## References

- Presidio Documentation: https://microsoft.github.io/presidio/
- Pattern Recognizers: https://microsoft.github.io/presidio/analyzer/adding_recognizers/
- French Recognizers Config: `presidio-analyzer/presidio_analyzer/conf/french_recognizers.yaml`
