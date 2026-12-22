import logging
from typing import Dict, Any, List
from app.core.strategy import ai_strategy_context
from app.core.factory import DocumentFactory
from app.core.singleton import ai_service_manager

logger = logging.getLogger(__name__)

class DocumentReflectionService:
    """
    Reflection AI Design Pattern Implementation.
    Performs autonomous self-critique, audits generated drafts against statutory benchmarks,
    detects omitted clauses, and produces actionable legal enhancement recommendations.
    """

    def review_draft(self, document_type: str, content: str) -> Dict[str, Any]:
        """
        Executes the reflection loop.
        Evaluates draft completeness and outputs compliance report.
        """
        generator = DocumentFactory.create(document_type)
        mandatory_clauses = generator.mandatory_statutory_clauses

        strategy = ai_strategy_context.current_strategy
        logger.info(f"[Reflection Pattern] Running critique on '{document_type}' using {strategy.strategy_name}")

        critique_result = strategy.critique_and_reflect(content, document_type, mandatory_clauses)

        ai_service_manager.total_reflections += 1
        ai_service_manager.log_action("REFLECTION_REVIEW", {
            "document_type": document_type,
            "strategy": strategy.strategy_name,
            "score": critique_result.get("score")
        })

        return critique_result

    def suggest_missing_clause_text(self, document_type: str, clause_name: str) -> str:
        """Generates ready-to-insert clause text for a missing mandatory clause."""
        templates = {
            "Termination, Notice Period & Handover of Vacant Possession": """
CLAUSE: TERMINATION AND VACANT POSSESSION
Either party may terminate this Agreement by giving not less than thirty (30) days' written notice to the other party. Upon termination, the Tenant shall immediately settle all pending utility dues, clear any rent arrears, and peacefully handover vacant physical possession of the schedule premises to the Landlord in original condition, normal wear and tear excepted.
""",
            "Dispute Resolution & Jurisdiction": """
CLAUSE: DISPUTE RESOLUTION AND GOVERNING LAW
Any dispute, difference, or controversy arising out of or in connection with this Agreement shall in the first instance be settled amicably through mutual negotiations within fifteen (15) days. Failing amicable resolution, the dispute shall be referred to arbitration in accordance with the Arbitration and Conciliation Act, 1996, and the civil courts of the agreed jurisdiction city shall have exclusive jurisdiction.
""",
            "Intellectual Property Assignment (Work-Made-For-Hire)": """
CLAUSE: INTELLECTUAL PROPERTY OWNERSHIP AND ASSIGNMENT
All works of authorship, designs, computer programs, algorithms, and inventions created by the Employee/Contractor in performance of duties hereunder shall constitute 'works made for hire' under Section 17 of the Indian Copyright Act, 1957. The Employee/Contractor hereby irrevocably assigns all global right, title, and interest in and to such intellectual property exclusively to the Company.
""",
            "Standard of Care and Non-Disclosure Obligations": """
CLAUSE: CONFIDENTIALITY AND SECURITY STANDARDS
The Receiving Party shall maintain all Confidential Information in strictest confidence and implement reasonable security practices under Section 43A of the Information Technology Act, 2000. Access shall be limited strictly to authorized personnel with a verifiable need-to-know who are bound by non-disclosure agreements at least as stringent as this Agreement.
"""
        }
        for k, text in templates.items():
            if k.lower() in clause_name.lower():
                return text.strip()

        return f"""
CLAUSE: {clause_name.upper()}
The parties agree to observe all statutory obligations and mutual covenants regarding {clause_name} in strict adherence to applicable Indian laws and standard commercial prudence.
""".strip()

reflection_service = DocumentReflectionService()
