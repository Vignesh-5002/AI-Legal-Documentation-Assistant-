import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import db_manager, LegalKnowledge
from app.core.rag import vector_store
from app.api.auth_routes import router as auth_router
from app.api.document_routes import router as doc_router
from app.api.pattern_routes import router as pattern_router
from app.api.settings_routes import router as settings_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("ai_legal_assistant")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Powered Legal Documentation Assistant using RAG, Prompt Chaining, Reflection, and GoF Design Patterns (Factory, Strategy, Singleton, Observer)."
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_router)
app.include_router(doc_router)
app.include_router(pattern_router)
app.include_router(settings_router)

@app.on_event("startup")
def startup_event():
    logger.info("Initializing Legal Documentation Assistant Backend...")
    # Seed statutory knowledge into DB if not already present
    try:
        db = db_manager.get_session()
        count = db.query(LegalKnowledge).count()
        if count == 0 and vector_store.documents:
            logger.info(f"Pre-seeding {len(vector_store.documents)} Indian statutory authorities into DB...")
            for d in vector_store.documents:
                entry = LegalKnowledge(
                    id=d["id"],
                    act=d.get("act", ""),
                    section=d.get("section", ""),
                    title=d.get("title", ""),
                    document_type=d.get("document_type", "All"),
                    clause_category=d.get("clause_category", ""),
                    text=d.get("text", ""),
                    practical_application=d.get("practical_application", "")
                )
                db.add(entry)
            db.commit()
            logger.info("Statutory legal corpus seeded successfully.")
        db.close()
    except Exception as e:
        logger.warning(f"Note on knowledge seeding: {e}")

@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "online",
        "database": db_manager.connection_status,
        "active_ai_strategy": settings.ACTIVE_STRATEGY,
        "docs_url": "/docs"
    }
