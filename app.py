"""
API FastAPI pour l'anonymisation de texte avec Microsoft Presidio
Optimisée pour le déploiement sur Railway
"""

import os
import re
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from presidio_analyzer import AnalyzerEngine, AnalyzerEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig


# Configuration depuis variable d'environnement
ANALYZER_CONF_FILE = os.environ.get(
    "ANALYZER_CONF_FILE",
    "presidio-analyzer/presidio_analyzer/conf/french_analyzer_full.yaml"
)

# Variables globales pour les engines
analyzer: AnalyzerEngine = None
anonymizer: AnonymizerEngine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestionnaire de cycle de vie de l'application
    Initialise les engines au démarrage
    """
    global analyzer, anonymizer

    print(f"🚀 Initialisation de Presidio avec la configuration : {ANALYZER_CONF_FILE}")

    try:
        # Vérifier que le fichier de configuration existe
        if not os.path.exists(ANALYZER_CONF_FILE):
            print(f"⚠️  Fichier de configuration non trouvé : {ANALYZER_CONF_FILE}")
            print(f"   Répertoire de travail : {os.getcwd()}")
            print(f"   Contenu du répertoire : {os.listdir('.')}")
            raise FileNotFoundError(f"Configuration file not found: {ANALYZER_CONF_FILE}")

        # Initialiser l'analyzer avec la configuration française
        provider = AnalyzerEngineProvider(analyzer_engine_conf_file=ANALYZER_CONF_FILE)
        analyzer = provider.create_engine()

        # Initialiser l'anonymizer
        anonymizer = AnonymizerEngine()

        print("✅ Presidio initialisé avec succès")
        print(f"   - Langues supportées : {analyzer.supported_languages}")

        # Afficher les entités supportées pour chaque langue
        for lang in analyzer.supported_languages:
            try:
                entities = analyzer.get_supported_entities(language=lang)
                print(f"   - Entités supportées pour '{lang}' : {len(entities)} types")
            except ValueError as e:
                print(f"   ⚠️  Aucun recognizer pour la langue '{lang}': {e}")

    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation de Presidio : {e}")
        import traceback
        traceback.print_exc()
        raise

    yield

    # Cleanup (si nécessaire)
    print("🛑 Arrêt de l'application")


# Créer l'application FastAPI
app = FastAPI(
    title="Presidio Anonymization API",
    description="API d'anonymisation de données personnelles en français avec Microsoft Presidio",
    version="1.0.0",
    lifespan=lifespan
)

# Configuration CORS (à adapter selon vos besoins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Modèles Pydantic pour la validation des requêtes/réponses

class AnalyzeRequest(BaseModel):
    text: str = Field(..., description="Texte à analyser", min_length=1)
    language: str = Field("fr", description="Code langue (ISO 639-1)", pattern="^[a-z]{2}(-[A-Z]{2})?$")
    score_threshold: Optional[float] = Field(None, ge=0.0, le=1.0, description="Seuil de confiance minimum")
    entities: Optional[List[str]] = Field(None, description="Liste des entités à détecter (toutes si vide)")


class AnonymizeRequest(BaseModel):
    text: str = Field(..., description="Texte à anonymiser", min_length=1)
    language: str = Field("fr", description="Code langue (ISO 639-1)", pattern="^[a-z]{2}(-[A-Z]{2})?$")
    score_threshold: Optional[float] = Field(None, ge=0.0, le=1.0, description="Seuil de confiance minimum")
    entities: Optional[List[str]] = Field(None, description="Liste des entités à anonymiser (toutes si vide)")
    anonymization_type: str = Field("replace", description="Type d'anonymisation : replace, mask, redact, hash, encrypt")
    mask_char: str = Field("*", description="Caractère de masquage (pour anonymization_type=mask)", max_length=1)


class EntityResult(BaseModel):
    entity_type: str
    start: int
    end: int
    score: float
    text: str


class AnalyzeResponse(BaseModel):
    entities: List[EntityResult]
    entity_count: int


class AnonymizeResponse(BaseModel):
    anonymized_text: str
    entities: List[EntityResult]
    entity_count: int


class SimpleAnonymizeRequest(BaseModel):
    text: str = Field(..., description="Texte à anonymiser", min_length=1)
    language: str = Field("fr", description="Code langue (ISO 639-1)")
    entreprise: Optional[str] = Field(None, description="Nom de l'entreprise à remplacer par <company>")


# Endpoints de l'API

@app.get("/")
async def root():
    """Page d'accueil de l'API"""
    return {
        "message": "Presidio Anonymization API",
        "status": "running",
        "documentation": "/docs",
        "health_check": "/health"
    }


@app.get("/health")
async def health_check():
    """Vérifier l'état de santé de l'API"""
    if analyzer is None or anonymizer is None:
        raise HTTPException(status_code=503, detail="Services not initialized")

    return {
        "status": "healthy",
        "analyzer": "ready",
        "anonymizer": "ready",
        "supported_languages": analyzer.supported_languages
    }


@app.get("/entities")
async def get_supported_entities(language: str = "fr"):
    """
    Obtenir la liste des entités supportées pour une langue donnée
    """
    try:
        entities = analyzer.get_supported_entities(language=language)
        return {
            "language": language,
            "entities": entities,
            "count": len(entities)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_text(request: AnalyzeRequest):
    """
    Analyser un texte pour détecter les informations personnelles (PII)
    sans les anonymiser
    """
    try:
        # Analyser le texte
        results = analyzer.analyze(
            text=request.text,
            language=request.language,
            score_threshold=request.score_threshold,
            entities=request.entities
        )

        # Construire la réponse
        entities = [
            EntityResult(
                entity_type=r.entity_type,
                start=r.start,
                end=r.end,
                score=r.score,
                text=request.text[r.start:r.end]
            )
            for r in results
        ]

        return AnalyzeResponse(
            entities=entities,
            entity_count=len(entities)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse : {str(e)}")


@app.post("/anonymize", response_model=AnonymizeResponse)
async def anonymize_text(request: AnonymizeRequest):
    """
    Anonymiser un texte en détectant et en masquant les informations personnelles (PII)
    """
    try:
        # Analyser le texte pour détecter les PII
        results = analyzer.analyze(
            text=request.text,
            language=request.language,
            score_threshold=request.score_threshold,
            entities=request.entities
        )

        # Configurer l'opérateur d'anonymisation
        operators = {}

        if request.anonymization_type == "replace":
            # Remplacer par des placeholders génériques
            for entity_type in set(r.entity_type for r in results):
                operators[entity_type] = OperatorConfig("replace", {"new_value": f"<{entity_type}>"})

        elif request.anonymization_type == "mask":
            # Masquer avec un caractère spécifique
            operators = {"DEFAULT": OperatorConfig("mask", {
                "masking_char": request.mask_char,
                "chars_to_mask": 100,  # Nombre de caractères à masquer
                "from_end": False
            })}

        elif request.anonymization_type == "redact":
            # Supprimer complètement le texte
            operators = {"DEFAULT": OperatorConfig("redact", {})}

        elif request.anonymization_type == "hash":
            # Hasher le texte
            operators = {"DEFAULT": OperatorConfig("hash", {})}

        elif request.anonymization_type == "encrypt":
            # Chiffrer le texte (nécessite une clé)
            operators = {"DEFAULT": OperatorConfig("encrypt", {"key": "WmZq4t7w!z%C*F-J"})}  # Clé exemple

        else:
            raise HTTPException(
                status_code=400,
                detail=f"Type d'anonymisation non supporté : {request.anonymization_type}"
            )

        # Anonymiser le texte
        anonymized_result = anonymizer.anonymize(
            text=request.text,
            analyzer_results=results,
            operators=operators
        )

        # Construire la réponse
        entities = [
            EntityResult(
                entity_type=r.entity_type,
                start=r.start,
                end=r.end,
                score=r.score,
                text=request.text[r.start:r.end]
            )
            for r in results
        ]

        return AnonymizeResponse(
            anonymized_text=anonymized_result.text,
            entities=entities,
            entity_count=len(entities)
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'anonymisation : {str(e)}")


@app.post("/anonymize/simple")
async def anonymize_simple(request: SimpleAnonymizeRequest):
    """
    Endpoint simplifié pour anonymiser rapidement un texte
    Retourne uniquement le texte anonymisé
    Accepte JSON body avec 'text', 'language' et optionnellement 'entreprise'
    """
    try:
        # Anonymisation standard Presidio
        results = analyzer.analyze(text=request.text, language=request.language)
        anonymized_result = anonymizer.anonymize(text=request.text, analyzer_results=results)

        final_text = anonymized_result.text

        # Post-traitement: Remplacement du nom d'entreprise si fourni
        company = (request.entreprise or "").strip()
        if company:
            # Échapper les caractères spéciaux regex dans le nom d'entreprise
            escaped_company = re.escape(company)
            # Lookarounds pour éviter remplacements partiels (supporte AT&T, L'Oréal, etc.)
            final_text = re.sub(
                pattern=rf"(?<![\w]){escaped_company}(?![\w])",
                repl="<company>",
                string=final_text,
                flags=re.IGNORECASE
            )

        return {
            "original_length": len(request.text),
            "anonymized_text": final_text,
            "anonymized_length": len(final_text),
            "entities_found": len(results)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    # Pour le développement local
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=True  # Désactiver en production
    )
