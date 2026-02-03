"""
Script de test local pour l'API Presidio
Lance l'API en local et effectue des tests
"""

import time
import requests
import subprocess
import sys
from pathlib import Path


def check_dependencies():
    """Vérifier que les dépendances sont installées"""
    print("🔍 Vérification des dépendances...")

    try:
        import fastapi
        import presidio_analyzer
        import presidio_anonymizer
        import spacy
        print("✅ Toutes les dépendances Python sont installées")
    except ImportError as e:
        print(f"❌ Dépendance manquante : {e}")
        print("\nInstallez les dépendances avec :")
        print("  pip install -r requirements.txt")
        sys.exit(1)

    # Vérifier que le modèle spaCy est téléchargé
    try:
        nlp = spacy.load("fr_core_news_lg")
        print("✅ Modèle spaCy fr_core_news_lg chargé")
    except OSError:
        print("❌ Modèle spaCy fr_core_news_lg non trouvé")
        print("\nTéléchargez le modèle avec :")
        print("  python -m spacy download fr_core_news_lg")
        sys.exit(1)


def start_server():
    """Démarrer le serveur FastAPI"""
    print("\n🚀 Démarrage du serveur FastAPI...")
    print("   URL: http://localhost:8000")
    print("   Documentation: http://localhost:8000/docs")
    print("\n⏳ Attendez quelques secondes pour l'initialisation de Presidio...\n")

    # Lancer le serveur en arrière-plan
    process = subprocess.Popen(
        ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # Attendre que le serveur démarre
    max_retries = 30
    for i in range(max_retries):
        try:
            response = requests.get("http://localhost:8000/health", timeout=2)
            if response.status_code == 200:
                print("✅ Serveur démarré avec succès !\n")
                return process
        except requests.exceptions.RequestException:
            pass

        time.sleep(1)
        if i % 5 == 0:
            print(f"   Attente du serveur... ({i}/{max_retries}s)")

    print("❌ Le serveur n'a pas démarré dans le temps imparti")
    process.kill()
    sys.exit(1)


def test_health():
    """Tester l'endpoint /health"""
    print("=" * 70)
    print("TEST 1 : Endpoint /health")
    print("=" * 70)

    response = requests.get("http://localhost:8000/health")
    print(f"Status: {response.status_code}")
    print(f"Réponse: {response.json()}\n")

    assert response.status_code == 200, "Health check failed"
    print("✅ Test réussi\n")


def test_entities():
    """Tester l'endpoint /entities"""
    print("=" * 70)
    print("TEST 2 : Endpoint /entities")
    print("=" * 70)

    response = requests.get("http://localhost:8000/entities?language=fr")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Nombre d'entités supportées: {data['count']}")
    print(f"Entités: {', '.join(data['entities'][:10])}...\n")

    assert response.status_code == 200, "Entities endpoint failed"
    print("✅ Test réussi\n")


def test_analyze():
    """Tester l'endpoint /analyze"""
    print("=" * 70)
    print("TEST 3 : Endpoint /analyze")
    print("=" * 70)

    texte = "Je m'appelle Jean Dupont, j'habite à Paris. Mon email est jean.dupont@example.fr et mon téléphone est 06 12 34 56 78."

    payload = {
        "text": texte,
        "language": "fr"
    }

    response = requests.post("http://localhost:8000/analyze", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Texte original: {texte}")
    print("\nEntités détectées:")

    data = response.json()
    for entity in data['entities']:
        print(f"  - {entity['entity_type']}: '{entity['text']}' (score: {entity['score']:.2f})")

    print(f"\nTotal: {data['entity_count']} entités détectées")

    assert response.status_code == 200, "Analyze endpoint failed"
    assert data['entity_count'] > 0, "No entities detected"
    print("\n✅ Test réussi\n")


def test_anonymize():
    """Tester l'endpoint /anonymize"""
    print("=" * 70)
    print("TEST 4 : Endpoint /anonymize (replace)")
    print("=" * 70)

    texte = """
    Bonjour,
    Je m'appelle Marie Curie et j'habite au 15 rue de la République, 75001 Paris.
    Vous pouvez me contacter :
    - Email : marie.curie@sorbonne.fr
    - Téléphone : 01 42 56 78 90
    - Mobile : 06 98 76 54 32
    Mon numéro de sécurité sociale est 2 89 05 75 116 157 80.
    Le SIRET de mon entreprise est 732 829 320 00074.
    """

    payload = {
        "text": texte,
        "language": "fr",
        "anonymization_type": "replace"
    }

    response = requests.post("http://localhost:8000/anonymize", json=payload)
    print(f"Status: {response.status_code}")

    data = response.json()

    print("\n📝 Texte original:")
    print(texte)

    print("\n🔒 Texte anonymisé:")
    print(data['anonymized_text'])

    print(f"\n📊 Entités détectées et anonymisées:")
    for entity in data['entities']:
        print(f"  - {entity['entity_type']}: '{entity['text']}' (score: {entity['score']:.2f})")

    print(f"\nTotal: {data['entity_count']} entités anonymisées")

    assert response.status_code == 200, "Anonymize endpoint failed"
    assert data['entity_count'] > 0, "No entities anonymized"
    print("\n✅ Test réussi\n")


def test_anonymize_mask():
    """Tester l'endpoint /anonymize avec masquage"""
    print("=" * 70)
    print("TEST 5 : Endpoint /anonymize (mask)")
    print("=" * 70)

    texte = "Mon SIRET est 732 829 320 00074 et mon email est contact@example.fr"

    payload = {
        "text": texte,
        "language": "fr",
        "anonymization_type": "mask",
        "mask_char": "*"
    }

    response = requests.post("http://localhost:8000/anonymize", json=payload)
    print(f"Status: {response.status_code}")

    data = response.json()

    print(f"\n📝 Texte original: {texte}")
    print(f"🔒 Texte masqué: {data['anonymized_text']}")

    assert response.status_code == 200, "Mask anonymization failed"
    print("\n✅ Test réussi\n")


def test_anonymize_simple():
    """Tester l'endpoint /anonymize/simple"""
    print("=" * 70)
    print("TEST 6 : Endpoint /anonymize/simple")
    print("=" * 70)

    texte = "Pierre Martin habite à Lyon, email: pierre@example.fr"

    response = requests.post(
        "http://localhost:8000/anonymize/simple",
        params={"text": texte, "language": "fr"}
    )

    print(f"Status: {response.status_code}")
    data = response.json()

    print(f"\n📝 Texte original: {texte}")
    print(f"🔒 Texte anonymisé: {data['anonymized_text']}")
    print(f"📊 Entités trouvées: {data['entities_found']}")

    assert response.status_code == 200, "Simple anonymize failed"
    print("\n✅ Test réussi\n")


def test_cgv():
    """Tester avec un extrait de CGV réelles"""
    print("=" * 70)
    print("TEST 7 : Anonymisation de CGV")
    print("=" * 70)

    cgv_text = """
    ARTICLE 5 - DONNÉES PERSONNELLES

    Les informations recueillies sont destinées à SOCIETE EXEMPLE, SARL au capital de 10 000 €,
    dont le siège social est situé au 123 Avenue des Champs-Élysées, 75008 Paris,
    immatriculée au RCS de Paris sous le numéro SIRET 849 123 456 00019.

    Pour toute demande, contactez-nous :
    - Email : contact@example-shop.fr
    - Téléphone : 01 42 56 78 90

    Le responsable du traitement est Monsieur Jean-Pierre Dubois.
    """

    payload = {
        "text": cgv_text,
        "language": "fr",
        "anonymization_type": "replace"
    }

    response = requests.post("http://localhost:8000/anonymize", json=payload)
    data = response.json()

    print(f"Status: {response.status_code}")
    print(f"\n📊 {data['entity_count']} entités détectées dans les CGV")

    print("\n🔒 CGV anonymisées:")
    print(data['anonymized_text'])

    assert response.status_code == 200, "CGV anonymization failed"
    print("\n✅ Test réussi\n")


def main():
    """Fonction principale"""
    print("\n" + "=" * 70)
    print("🧪 TESTS DE L'API PRESIDIO EN LOCAL")
    print("=" * 70 + "\n")

    # Vérifier les dépendances
    check_dependencies()

    # Démarrer le serveur
    server_process = start_server()

    try:
        # Exécuter les tests
        test_health()
        test_entities()
        test_analyze()
        test_anonymize()
        test_anonymize_mask()
        test_anonymize_simple()
        test_cgv()

        print("\n" + "=" * 70)
        print("✅ TOUS LES TESTS ONT RÉUSSI !")
        print("=" * 70)
        print("\n📚 Pour plus d'informations, consultez :")
        print("   - Documentation interactive : http://localhost:8000/docs")
        print("   - Guide de déploiement : RAILWAY_DEPLOYMENT.md")
        print("\n🚀 Prêt pour le déploiement sur Railway !")
        print("\n💡 Le serveur continue de tourner. Appuyez sur Ctrl+C pour arrêter.\n")

        # Garder le serveur actif
        server_process.wait()

    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt du serveur...")
        server_process.terminate()
        server_process.wait()
        print("✅ Serveur arrêté\n")

    except Exception as e:
        print(f"\n❌ Une erreur est survenue : {e}")
        server_process.terminate()
        server_process.wait()
        sys.exit(1)


if __name__ == "__main__":
    main()
