"""Tests for French custom recognizers (FR_LEGAL_FORM and FR_CAPITAL)."""
import pytest
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider


@pytest.fixture(scope="module")
def french_analyzer():
    """Fixture to create French analyzer with custom recognizers."""
    # Load analyzer with French recognizers configuration
    provider = RecognizerRegistryProvider(
        conf_file="presidio_analyzer/conf/french_recognizers.yaml"
    )
    registry = provider.create_recognizer_registry()

    analyzer = AnalyzerEngine(registry=registry)
    return analyzer


class TestFrLegalFormRecognizer:
    """Test cases for French legal form recognizer."""

    def test_sarl_detection(self, french_analyzer):
        """Test detection of SARL."""
        text = "La société SARL Dupont"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        assert len(results) == 1
        assert results[0].entity_type == "FR_LEGAL_FORM"
        assert text[results[0].start:results[0].end] == "SARL"

    def test_sarl_with_dots(self, french_analyzer):
        """Test detection of S.A.R.L. with dots."""
        text = "Entreprise S.A.R.L. Martin"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        assert len(results) == 1
        assert "S.A.R.L." in text[results[0].start:results[0].end]

    def test_sas_sasu_detection(self, french_analyzer):
        """Test detection of SAS and SASU."""
        text = "SAS TechCorp et SASU Innovation dans le secteur RCS"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        assert len(results) == 2
        entities_found = [text[r.start:r.end] for r in results]
        assert "SAS" in entities_found
        assert "SASU" in entities_found

    def test_multiple_forms(self, french_analyzer):
        """Test detection of multiple legal forms."""
        text = "Les formes SARL, EURL, SCI et EARL sont courantes"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        # Should detect at least SARL, EURL, SCI, EARL
        assert len(results) >= 4

    def test_sci_detection(self, french_analyzer):
        """Test detection of SCI."""
        text = "SCI Les Tilleuls immatriculée au RCS"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        assert len(results) >= 1
        assert any("SCI" in text[r.start:r.end] for r in results)

    def test_sasu_dupont(self, french_analyzer):
        """Test detection of SASU in realistic context."""
        text = "SASU DUPONT au capital social de 1000 EUR"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        assert len(results) >= 1
        assert any("SASU" in text[r.start:r.end] for r in results)

    # Negative tests (false positives to avoid)

    def test_sa_maison_no_match(self, french_analyzer):
        """CRITICAL: 'sa maison' should NOT match FR_LEGAL_FORM with threshold=0.5."""
        text = "Il a vendu sa maison"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        # Should be empty or not contain "sa"
        for result in results:
            detected_text = text[result.start:result.end].lower()
            assert detected_text != "sa", f"False positive: detected '{detected_text}' in '{text}'"

    def test_sa_voiture_no_match(self, french_analyzer):
        """Test that 'sa voiture' does NOT match."""
        text = "sa voiture est rouge"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )
        # Should not detect "sa"
        for result in results:
            detected_text = text[result.start:result.end].lower()
            assert detected_text != "sa", f"False positive: detected '{detected_text}'"

    def test_kbis_case_complete(self, french_analyzer):
        """Test realistic Kbis document text."""
        text = "SAS DUPONT, au capital social de 10 000 €, immatriculée au RCS de Paris"
        results = french_analyzer.analyze(
            text=text, language="fr", score_threshold=0.5
        )

        # Should detect both FR_LEGAL_FORM and FR_CAPITAL
        entities = [r.entity_type for r in results]
        assert "FR_LEGAL_FORM" in entities, "SAS not detected!"
        assert "FR_CAPITAL" in entities, "Capital not detected!"

        # No false positives
        assert len(results) >= 2  # At least legal form + capital

    def test_normal_text_no_match(self, french_analyzer):
        """Test that normal text does NOT trigger detections."""
        text = "Il a vendu sa maison. Le capital humain est important."
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )

        # Should not detect "sa" as legal form
        for result in results:
            detected_text = text[result.start:result.end].lower()
            assert detected_text != "sa", f"False positive: '{detected_text}'"

    def test_threshold_demonstration(self, french_analyzer):
        """Demonstrate the importance of score_threshold."""
        text = "sa maison"

        # Without threshold (or threshold=0.0)
        results_no_threshold = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.0
        )

        # With threshold=0.5
        results_with_threshold = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_LEGAL_FORM"], score_threshold=0.5
        )

        # With threshold, should filter out "sa" (score 0.30 < 0.5)
        sa_detections_filtered = [
            r for r in results_with_threshold
            if text[r.start:r.end].lower() == "sa"
        ]
        assert len(sa_detections_filtered) == 0, \
            "Threshold should filter 'sa' detections"


class TestFrCapitalRecognizer:
    """Test cases for French capital recognizer."""

    def test_capital_basic(self, french_analyzer):
        """Test basic 'au capital de X €' detection."""
        text = "au capital de 760 €"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 1
        assert results[0].entity_type == "FR_CAPITAL"

    def test_capital_social(self, french_analyzer):
        """Test 'au capital social de X EUR' detection."""
        text = "au capital social de 1000 EUR"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 1

    def test_capital_no_space(self, french_analyzer):
        """Test 'capital: 5000€' without space."""
        text = "capital: 5000€"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 1

    def test_capital_k_euro(self, french_analyzer):
        """Test 'au capital de 150 k€'."""
        text = "au capital de 150 k€"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 1

    def test_capital_with_commas(self, french_analyzer):
        """Test capital with French number formatting."""
        text = "au capital de 1 000,00 €"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 1

    def test_capital_with_punctuation(self, french_analyzer):
        """Test capital detection with surrounding punctuation."""
        text = "SARL X, au capital de 10000 EUR, située à Paris"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        capital_results = [r for r in results if r.entity_type == "FR_CAPITAL"]
        assert len(capital_results) == 1

    # Negative tests (false positives to avoid)

    def test_capital_humain_no_match(self, french_analyzer):
        """CRITICAL: 'capital humain' should NOT match (no € or EUR)."""
        text = "Le capital humain est notre force"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 0, f"False positive detected: {results}"

    def test_capitalisme_no_match(self, french_analyzer):
        """Test that 'capitalisme' does NOT match."""
        text = "Le capitalisme est un système économique"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 0

    def test_capital_without_currency_no_match(self, french_analyzer):
        """Test that capital without currency symbol does NOT match."""
        text = "Le capital de cette banque est important"
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 0

    def test_normal_text_capital_no_match(self, french_analyzer):
        """Test normal text with 'capital' does NOT trigger."""
        text = "Il a vendu sa maison. Le capital humain est important."
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == 0, f"False positives detected: {results}"


class TestIntegration:
    """Integration tests for both recognizers together."""

    def test_kbis_complete(self, french_analyzer):
        """Test complete Kbis case with both recognizers."""
        text = "SAS DUPONT, au capital social de 10 000 €, immatriculée au RCS de Paris"
        results = french_analyzer.analyze(text=text, language="fr", score_threshold=0.5)

        entities = [r.entity_type for r in results]

        # Should detect both FR_LEGAL_FORM and FR_CAPITAL
        assert "FR_LEGAL_FORM" in entities, "Legal form not detected!"
        assert "FR_CAPITAL" in entities, "Capital not detected!"

        # Should have at least these 2 entities
        assert len(results) >= 2

    def test_normal_text_complete(self, french_analyzer):
        """Test that normal text has NO detections."""
        text = "Il a vendu sa maison. Le capital humain est important."
        results = french_analyzer.analyze(text=text, language="fr", score_threshold=0.5)

        # Filter to only our custom entities
        custom_results = [
            r for r in results
            if r.entity_type in ["FR_LEGAL_FORM", "FR_CAPITAL"]
        ]

        assert len(custom_results) == 0, \
            f"False positives detected: {custom_results}"

    def test_sarl_with_capital(self, french_analyzer):
        """Test SARL with capital detection."""
        text = "SARL Dupont au capital de 760 € située à Paris"
        results = french_analyzer.analyze(text=text, language="fr", score_threshold=0.5)

        entities = [r.entity_type for r in results]

        # Should detect both
        assert "FR_LEGAL_FORM" in entities
        assert "FR_CAPITAL" in entities

class TestFrCapitalVariants:
    """Test cases for French capital recognizer variants."""

    @pytest.mark.parametrize(
        "text,expected_count",
        [
            # Espaces normaux
            ("AU CAPITAL DE 10 000 EUROS\n    Siège social", 1),
            # Point séparateur
            ("au capital de 10.000 €", 1),
            # Décimales
            ("Capital social de 10 000,00 EUR", 1),
            # Sans "de", juste ":"
            ("Capital : 50 000 €", 1),
            # Texte après montant
            ("capital de 100 000 € entièrement libéré", 1),
            # k€
            ("Au capital de 150 k€", 1),
            # Casse mixte
            ("Au Capital Social De 10000 euros", 1),
        ],
    )
    def test_fr_capital_variants(self, french_analyzer, text, expected_count):
        """Test FR_CAPITAL with various formats."""
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_CAPITAL"], score_threshold=0.5
        )
        assert len(results) == expected_count, f"Failed for: {text}"


class TestFrRcsCity:
    """Test cases for French RCS city recognizer."""

    @pytest.mark.parametrize(
        "text,expected_count,expected_city",
        [
            ("REGISTRE DU COMMERCE ET DES SOCIÉTÉS DE GRENOBLE", 1, "GRENOBLE"),
            ("RCS de Paris", 1, "Paris"),
            ("immatriculée à LYON", 1, "LYON"),
            ("Greffe de SAINT-ÉTIENNE", 1, "SAINT-ÉTIENNE"),
            ("Tribunal de Commerce d'AIX-EN-PROVENCE", 1, "AIX-EN-PROVENCE"),
        ],
    )
    def test_fr_rcs_city(self, french_analyzer, text, expected_count, expected_city):
        """Test FR_RCS_CITY detection."""
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_RCS_CITY"], score_threshold=0.5
        )
        assert len(results) == expected_count
        if expected_count > 0:
            assert expected_city in text[results[0].start:results[0].end]


class TestFrAddressContext:
    """Test cases for French address with context."""

    @pytest.mark.parametrize(
        "text,expected_score_min",
        [
            # Sans contexte -> score 0.7
            ("279 rue des écoles – 38410 vaulnaveys-le-haut", 0.6),
            # Avec contexte "Siège social:" -> score 0.9
            ("Siège social : 279 rue des écoles – 38410 vaulnaveys-le-haut", 0.85),
            ("domicile : 12 avenue de la République, 75011 Paris", 0.85),
        ],
    )
    def test_fr_address_context_score(self, french_analyzer, text, expected_score_min):
        """Test FR_ADDRESS with and without context."""
        results = french_analyzer.analyze(
            text=text, language="fr", entities=["FR_ADDRESS"], score_threshold=0.5
        )
        assert len(results) >= 1
        # Le score le plus élevé devrait être >= expected_score_min
        max_score = max([r.score for r in results])
        assert max_score >= expected_score_min, f"Expected score >= {expected_score_min}, got {max_score}"
