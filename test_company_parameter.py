import requests

BASE_URL = "http://localhost:8000"

def test_company_replacement_case_insensitive():
    """Test que le nom d'entreprise est remplacé (case-insensitive)"""
    response = requests.post(
        f"{BASE_URL}/anonymize/simple",
        json={
            "text": "Je travaille chez Google, GOOGLE et google sont la même entreprise.",
            "language": "fr",
            "entreprise": "Google"
        }
    )
    assert response.status_code == 200
    result = response.json()
    anonymized = result["anonymized_text"]

    # Vérifier que toutes les variations sont remplacées
    assert "Google" not in anonymized
    assert "GOOGLE" not in anonymized
    assert "google" not in anonymized
    assert anonymized.count("<company>") == 3

def test_company_with_other_entities():
    """Test combinaison entreprise + autres entités PII"""
    response = requests.post(
        f"{BASE_URL}/anonymize/simple",
        json={
            "text": "Contact Google: contact@google.com, 01 23 45 67 89",
            "language": "fr",
            "entreprise": "Google"
        }
    )
    assert response.status_code == 200
    result = response.json()
    anonymized = result["anonymized_text"]

    # "Google" doit être remplacé
    assert "<company>" in anonymized
    # Email doit être anonymisé complètement (post-processing)
    assert "<EMAIL_ADDRESS>" in anonymized or "EMAIL_ADDRESS" in anonymized
    # "google" dans l'email ne doit PAS être séparément visible
    assert "google.com" not in anonymized.lower()

def test_company_word_boundaries():
    """Test que seuls les mots complets sont remplacés"""
    response = requests.post(
        f"{BASE_URL}/anonymize/simple",
        json={
            "text": "Google est différent de Googler et GoogleMaps",
            "language": "fr",
            "entreprise": "Google"
        }
    )
    assert response.status_code == 200
    result = response.json()
    anonymized = result["anonymized_text"]

    # "Google" seul doit être remplacé
    assert anonymized.count("<company>") == 1
    # "Googler" et "GoogleMaps" ne doivent PAS être remplacés
    assert "Googler" in anonymized
    assert "GoogleMaps" in anonymized

def test_company_special_characters():
    """Test avec noms d'entreprise contenant caractères spéciaux"""
    test_cases = [
        ("AT&T", "Contact AT&T pour assistance", "<company>"),
        ("L'Oréal", "Produits L'Oréal en vente", "<company>"),
        ("C&A", "Magasin C&A ouvert", "<company>")
    ]

    for company_name, text, expected in test_cases:
        response = requests.post(
            f"{BASE_URL}/anonymize/simple",
            json={
                "text": text,
                "language": "fr",
                "entreprise": company_name
            }
        )
        assert response.status_code == 200
        assert expected in response.json()["anonymized_text"]

def test_company_whitespace_handling():
    """Test validation de l'input avec espaces"""
    response = requests.post(
        f"{BASE_URL}/anonymize/simple",
        json={
            "text": "Google est une entreprise",
            "language": "fr",
            "entreprise": "  Google  "  # Espaces en trop
        }
    )
    assert response.status_code == 200
    # Doit quand même remplacer après strip()
    assert "<company>" in response.json()["anonymized_text"]

def test_no_company_parameter():
    """Test que l'endpoint fonctionne toujours sans le paramètre entreprise"""
    response = requests.post(
        f"{BASE_URL}/anonymize/simple",
        json={
            "text": "Je travaille chez Google",
            "language": "fr"
        }
    )
    assert response.status_code == 200
    result = response.json()
    # "Google" ne devrait PAS être remplacé si pas de paramètre entreprise
    assert "Google" in result["anonymized_text"]


if __name__ == "__main__":
    print("Running tests...")
    try:
        test_company_replacement_case_insensitive()
        print("✅ test_company_replacement_case_insensitive passed")
    except AssertionError as e:
        print(f"❌ test_company_replacement_case_insensitive failed: {e}")

    try:
        test_company_with_other_entities()
        print("✅ test_company_with_other_entities passed")
    except AssertionError as e:
        print(f"❌ test_company_with_other_entities failed: {e}")

    try:
        test_company_word_boundaries()
        print("✅ test_company_word_boundaries passed")
    except AssertionError as e:
        print(f"❌ test_company_word_boundaries failed: {e}")

    try:
        test_company_special_characters()
        print("✅ test_company_special_characters passed")
    except AssertionError as e:
        print(f"❌ test_company_special_characters failed: {e}")

    try:
        test_company_whitespace_handling()
        print("✅ test_company_whitespace_handling passed")
    except AssertionError as e:
        print(f"❌ test_company_whitespace_handling failed: {e}")

    try:
        test_no_company_parameter()
        print("✅ test_no_company_parameter passed")
    except AssertionError as e:
        print(f"❌ test_no_company_parameter failed: {e}")

    print("\nAll tests completed!")
