import logging
from typing import Dict, Any, List
from app.core.rag import vector_store
from app.core.factory import DocumentFactory

logger = logging.getLogger(__name__)

class LegalToolRegistry:
    """
    Tool Use Pattern Implementation.
    Exposes controlled, deterministic tools that the AI pipeline can invoke.
    """

    @staticmethod
    def search_legal_database(query: str, document_type: str = "All", top_k: int = 3) -> List[Dict[str, Any]]:
        """Tool 1: Queries Indian legal acts and statutes via RAG."""
        logger.info(f"[Tool: search_legal_database] Query: '{query}', Type: '{document_type}'")
        return vector_store.search(query=query, top_k=top_k, document_type_filter=document_type)

    @staticmethod
    def validate_required_fields(document_type: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Tool 2: Evaluates user input against the document factory's required schema."""
        generator = DocumentFactory.create(document_type)
        is_valid, missing = generator.validate_input(input_data)
        return {
            "is_valid": is_valid,
            "missing_fields": missing,
            "total_fields": len(generator.required_fields),
            "provided_fields": len(input_data)
        }

    @staticmethod
    def calculate_stamp_duty_estimate(document_type: str, consideration_amount: float = 0.0, state: str = "Karnataka") -> Dict[str, Any]:
        """Tool 3: Computes estimated Indian stamp duty according to state schedule."""
        # Standard indicative stamp duty rates in India
        rates = {
            "Rental Agreement": {"base_stamp": 200, "rate_percent": 0.5, "max": 1000},
            "Non-Disclosure Agreement (NDA)": {"base_stamp": 100, "rate_percent": 0.0, "max": 200},
            "Employment Contract": {"base_stamp": 200, "rate_percent": 0.0, "max": 500},
            "Service Agreement": {"base_stamp": 500, "rate_percent": 0.1, "max": 5000},
            "Partnership Agreement": {"base_stamp": 1000, "rate_percent": 1.0, "max": 5000},
        }
        spec = rates.get(document_type, {"base_stamp": 200, "rate_percent": 0.1, "max": 1000})
        duty = max(spec["base_stamp"], min(spec["max"], int(spec["base_stamp"] + (consideration_amount * spec["rate_percent"] / 100))))
        return {
            "document_type": document_type,
            "state": state,
            "estimated_stamp_duty_inr": duty,
            "recommended_paper": "Non-Judicial e-Stamp Paper / Franking",
            "statutory_note": "Under Indian Stamp Act, 1899 and state amendments, agreement must be stamped before or at time of execution."
        }

    @staticmethod
    def get_tool_catalog() -> List[Dict[str, Any]]:
        return [
            {
                "tool_name": "search_legal_database",
                "description": "Performs vector semantic search over Indian Statutes and Acts",
                "parameters": ["query", "document_type", "top_k"]
            },
            {
                "tool_name": "validate_required_fields",
                "description": "Validates user form data against document schema",
                "parameters": ["document_type", "input_data"]
            },
            {
                "tool_name": "calculate_stamp_duty_estimate",
                "description": "Estimates state-wise stamp duty requirements under Indian law",
                "parameters": ["document_type", "consideration_amount", "state"]
            }
        ]

legal_tools = LegalToolRegistry()
