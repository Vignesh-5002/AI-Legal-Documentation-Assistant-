from fastapi import APIRouter
from app.core.factory import DocumentFactory
from app.core.strategy import ai_strategy_context
from app.core.singleton import ai_service_manager
from app.core.observer import document_subject, storage_observer, history_observer, audit_observer
from app.core.rag import vector_store
from app.core.tools import legal_tools
from app.config import settings

router = APIRouter(prefix="/api/patterns", tags=["Design Patterns Showcase"])

@router.get("/overview")
def get_design_patterns_overview():
    """
    Returns comprehensive metadata, live state, and telemetry for all
    GoF and AI design patterns implemented in the project.
    Directly powers the interactive Viva Presentation Mode in the UI.
    """
    # 1. Factory Pattern Data
    factory_data = {
        "pattern_name": "Factory Pattern (GoF Creational)",
        "creator_class": "DocumentFactory",
        "abstract_product": "BaseDocumentGenerator",
        "concrete_products": [
            {"type": "Rental Agreement", "generator": "RentalAgreementGenerator", "statutes": "Transfer of Property Act, 1882"},
            {"type": "Non-Disclosure Agreement (NDA)", "generator": "NDAGenerator", "statutes": "Information Technology Act, 2000 & Contract Act"},
            {"type": "Employment Contract", "generator": "EmploymentContractGenerator", "statutes": "Indian Contract Act Sec 27 & Copyright Act"},
            {"type": "Service Agreement", "generator": "ServiceAgreementGenerator", "statutes": "Contract of Indemnity & Arbitration Act"},
            {"type": "Partnership Agreement", "generator": "PartnershipAgreementGenerator", "statutes": "Indian Partnership Act, 1932"}
        ],
        "viva_explanation": "Decouples the client UI from concrete document instantiation. Selecting a document type causes DocumentFactory.create() to instantiate the specialized generator containing tailored schemas and validation rules."
    }

    # 2. Strategy Pattern Data
    strategy_data = {
        "pattern_name": "Strategy Pattern (GoF Behavioral)",
        "context_class": "AIStrategyContext",
        "strategy_interface": "AIModelStrategy",
        "active_strategy": ai_strategy_context.current_strategy.strategy_name,
        "available_strategies": ai_strategy_context.list_strategies(),
        "viva_explanation": "Defines a family of AI generation algorithms (Google Gemini, OpenAI, Deterministic Rule Engine), encapsulates each one, and makes them interchangeable at runtime without modifying document generation code."
    }

    # 3. Singleton Pattern Data
    singleton_data = {
        "pattern_name": "Singleton Pattern (GoF Creational)",
        "instances": [
            {"class": "AIServiceManager", "instance_id": hex(id(ai_service_manager)), "purpose": "Single coordinator for AI telemetry and caching"},
            {"class": "Settings", "instance_id": hex(id(settings)), "purpose": "Single thread-safe global application configuration manager"},
            {"class": "LegalVectorStore", "instance_id": hex(id(vector_store)), "purpose": "Single loaded in-memory index of statutory knowledge base"}
        ],
        "viva_explanation": "Ensures critical resources (DB connection pools, AI coordinators, and Vector embeddings) have exactly one instance with global access, preventing redundant memory usage."
    }

    # 4. Observer Pattern Data
    observer_data = {
        "pattern_name": "Observer Pattern (GoF Behavioral)",
        "subject_class": "DocumentSubject",
        "attached_observers": [
            {"name": "StorageObserver", "event_types": ["DOCUMENT_CREATED", "DOCUMENT_UPDATED"], "action": "Creates automated version snapshot records in DB"},
            {"name": "HistoryObserver", "event_types": ["*"], "action": "Maintains chronological audit logs and version diff tracking"},
            {"name": "AuditNotificationObserver", "event_types": ["*"], "action": "Dispatches compliance alerts and real-time event broadcasts"}
        ],
        "recent_dispatched_events": history_observer.in_memory_event_history[-10:],
        "viva_explanation": "Defines a one-to-many dependency so that when a document is created, edited, or exported, all registered observers (storage, history, alerts) are notified and updated automatically."
    }

    # 5. AI Patterns Data
    ai_patterns_data = {
        "rag": {
            "pattern_name": "Retrieval-Augmented Generation (RAG)",
            "knowledge_base_size": len(vector_store.documents),
            "sources": ["Indian Contract Act 1872", "Transfer of Property Act 1882", "Information Technology Act 2000", "Indian Partnership Act 1932", "Arbitration Act 1996"],
            "retrieval_method": "TF-IDF Vector Space with Cosine Similarity Ranking (all-MiniLM compatible)"
        },
        "prompt_chaining": {
            "pattern_name": "Prompt Chaining",
            "stages": [
                "1. User Information Analysis & Field Validation",
                "2. Statutory Clause Identification",
                "3. RAG Semantic Knowledge Retrieval",
                "4. Contextual Document Drafting",
                "5. Reflection Quality Evaluation"
            ]
        },
        "tool_use": {
            "pattern_name": "Tool Use",
            "registered_tools": legal_tools.get_tool_catalog()
        },
        "reflection": {
            "pattern_name": "Reflection Pattern",
            "capabilities": ["Statutory clause gap detection", "Compliance scoring (0-100)", "Legal risk alerts", "Automatic missing clause text generator"]
        }
    }

    return {
        "gof_patterns": {
            "factory": factory_data,
            "strategy": strategy_data,
            "singleton": singleton_data,
            "observer": observer_data
        },
        "ai_patterns": ai_patterns_data,
        "telemetry": ai_service_manager.get_stats()
    }
