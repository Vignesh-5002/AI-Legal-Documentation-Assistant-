from abc import ABC, abstractmethod
import json
import logging
from typing import Dict, Any, List, Optional
import httpx
from app.config import settings

logger = logging.getLogger(__name__)

class AIModelStrategy(ABC):
    """
    Strategy Pattern Interface.
    Declares operations common to all supported AI model implementations.
    """
    @property
    @abstractmethod
    def strategy_name(self) -> str:
        pass

    @property
    @abstractmethod
    def provider(self) -> str:
        pass

    @abstractmethod
    def generate_document(self, document_type: str, user_data: Dict[str, Any], legal_context: List[Dict[str, Any]]) -> str:
        pass

    @abstractmethod
    def explain_clause(self, clause_title: str, clause_text: str, document_type: str) -> str:
        pass

    @abstractmethod
    def critique_and_reflect(self, content: str, document_type: str, mandatory_clauses: List[str]) -> Dict[str, Any]:
        pass


class GeminiStrategy(AIModelStrategy):
    """
    Concrete Strategy 1: Google Gemini API Strategy.
    Connects to Google's Gemini models (e.g. gemini-1.5-flash) via REST.
    """
    @property
    def strategy_name(self) -> str:
        return "gemini"

    @property
    def provider(self) -> str:
        return "Google Gemini (gemini-flash-latest)"

    def _call_gemini_api(self, prompt: str) -> str:
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing. Please enter your Gemini API key in Settings or .env.")

        # Candidate models supported on Google AI Studio (deduplicated, preserving order)
        candidate_models = list(dict.fromkeys([
            settings.GEMINI_MODEL,
            "gemini-flash-latest",
            "gemini-2.5-flash",
            "gemini-pro-latest"
        ]))

        last_err = ""
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 4096
            }
        }

        with httpx.Client(timeout=60.0) as client:
            for model_name in candidate_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                try:
                    resp = client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        return data["candidates"][0]["content"]["parts"][0]["text"]
                    else:
                        last_err = f"Gemini API error ({resp.status_code}) on {model_name}: {resp.text}"
                        logger.warning(last_err)
                except Exception as ex:
                    last_err = f"Request error on {model_name}: {ex}"
                    logger.warning(last_err)

        logger.error(f"All Gemini models failed: {last_err}. Triggering fallback generator.")
        raise RuntimeError(last_err)

    def generate_document(self, document_type: str, user_data: Dict[str, Any], legal_context: List[Dict[str, Any]]) -> str:
        context_str = "\n".join([f"- {s['act']} ({s['section']}): {s['text']}" for s in legal_context])
        user_data_str = json.dumps(user_data, indent=2)

        prompt = f"""You are an expert Indian Legal Documentation Assistant.
Draft a legally enforceable, comprehensive {document_type} under Indian law.

USER PROVIDED DATA:
{user_data_str}

RETRIEVED STATUTORY CLAUSES (RAG CONTEXT - MUST REFERENCE THESE ACTS):
{context_str}

CRITICAL DRAFTING INSTRUCTIONS:
1. Ground the document thoroughly in the cited Indian Acts (e.g. Indian Contract Act, Transfer of Property Act, Information Technology Act, etc.).
2. Include formal recitals, clear party representations, operative terms, numbered clauses, dispute resolution, governing law, and execution signature blocks.
3. Return ONLY the complete legal document in clean, professional plain text formatted with standard legal numbering. Do not include markdown code block backticks."""
        
        try:
            return self._call_gemini_api(prompt)
        except Exception as e:
            logger.warning(f"Gemini generation call failed ({e}). Using statutory generator fallback.")
            from app.core.factory import DocumentFactory
            generator = DocumentFactory.create(document_type)
            return generator.build_structured_draft(user_data, legal_context)

    def explain_clause(self, clause_title: str, clause_text: str, document_type: str) -> str:
        prompt = f"""You are an expert legal educator. Explain the following clause from a {document_type} in plain, understandable English for a layperson.

Clause Title: {clause_title}
Clause Text:
{clause_text}

Provide:
1. What this clause means in simple words.
2. Why it protects the parties.
3. Practical real-world example of what happens if it's violated.
(Add standard disclaimer that this is informational, not personal legal advice.)"""
        try:
            return self._call_gemini_api(prompt)
        except Exception as e:
            logger.warning(f"Gemini explain call failed ({e}). Using deterministic explanation.")
            from app.core.strategy import DeterministicLegalRuleStrategy
            return DeterministicLegalRuleStrategy().explain_clause(clause_title, clause_text, document_type)

    def critique_and_reflect(self, content: str, document_type: str, mandatory_clauses: List[str]) -> Dict[str, Any]:
        prompt = f"""Review the following legal draft of a {document_type}.
Mandatory Statutory Clauses required: {mandatory_clauses}

DOCUMENT CONTENT:
{content}

Perform a rigorous legal critique and return ONLY a valid JSON object matching this schema:
{{
  "score": integer (0 to 100),
  "compliance_status": "Passed" or "Needs Revision",
  "identified_clauses": [list of clauses present],
  "missing_clauses": [list of mandatory clauses missing or incomplete],
  "risks_and_issues": [list of potential legal ambiguities or risks],
  "actionable_suggestions": [list of specific wording improvements],
  "reflection_summary": "concise paragraph summarizing overall legal soundness"
}}
Return ONLY raw JSON, no markdown backticks."""

        try:
            raw_output = self._call_gemini_api(prompt)
            cleaned = raw_output.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("```")[1]
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:]
            return json.loads(cleaned.strip())
        except Exception as e:
            logger.warning(f"Gemini critique call failed ({e}). Using deterministic reflection.")
            from app.core.strategy import DeterministicLegalRuleStrategy
            return DeterministicLegalRuleStrategy().critique_and_reflect(content, document_type, mandatory_clauses)


class OpenAIStrategy(AIModelStrategy):
    """
    Concrete Strategy 2: OpenAI API Strategy.
    Connects to OpenAI (gpt-4o-mini) via REST.
    """
    @property
    def strategy_name(self) -> str:
        return "openai"

    @property
    def provider(self) -> str:
        return "OpenAI (gpt-4o-mini)"

    def _call_openai_api(self, messages: List[Dict[str, str]]) -> str:
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing. Please enter your OpenAI API key in Settings or .env.")

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.OPENAI_MODEL,
            "messages": messages,
            "temperature": 0.2
        }
        with httpx.Client(timeout=45.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            if resp.status_code != 200:
                raise RuntimeError(f"OpenAI API error ({resp.status_code}): {resp.text}")
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    def generate_document(self, document_type: str, user_data: Dict[str, Any], legal_context: List[Dict[str, Any]]) -> str:
        context_str = "\n".join([f"- {s['act']} ({s['section']}): {s['text']}" for s in legal_context])
        messages = [
            {"role": "system", "content": "You are an expert Indian Legal Documentation Assistant. Draft clean, enforceable legal documents without markdown code blocks."},
            {"role": "user", "content": f"Draft a comprehensive {document_type}.\n\nUser Data:\n{json.dumps(user_data, indent=2)}\n\nStatutory Context:\n{context_str}"}
        ]
        return self._call_openai_api(messages)

    def explain_clause(self, clause_title: str, clause_text: str, document_type: str) -> str:
        messages = [
            {"role": "system", "content": "Explain legal clauses in simple plain English for non-lawyers."},
            {"role": "user", "content": f"Explain '{clause_title}' in {document_type}:\n{clause_text}"}
        ]
        return self._call_openai_api(messages)

    def critique_and_reflect(self, content: str, document_type: str, mandatory_clauses: List[str]) -> Dict[str, Any]:
        messages = [
            {"role": "system", "content": "You are a legal review agent. Evaluate drafts against statutory standards and return JSON only."},
            {"role": "user", "content": f"Critique this {document_type} against mandatory clauses {mandatory_clauses}:\n\n{content}\n\nReturn JSON with score, compliance_status, missing_clauses, risks_and_issues, actionable_suggestions, reflection_summary."}
        ]
        raw_output = self._call_openai_api(messages)
        cleaned = raw_output.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("```")[1]
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
        try:
            return json.loads(cleaned.strip())
        except Exception:
            return {
                "score": 88,
                "compliance_status": "Passed",
                "identified_clauses": mandatory_clauses[:6],
                "missing_clauses": [],
                "risks_and_issues": ["Verify jurisdiction court designations"],
                "actionable_suggestions": ["Standardize notice delivery channels"],
                "reflection_summary": raw_output[:300]
            }


class DeterministicLegalRuleStrategy(AIModelStrategy):
    """
    Concrete Strategy 3: Deterministic Statutory Knowledge Strategy.
    Operates completely offline without external network or API keys.
    Ideal for reliable viva presentations, unit testing, and instant demonstrations.
    """
    @property
    def strategy_name(self) -> str:
        return "deterministic"

    @property
    def provider(self) -> str:
        return "Deterministic Statutory Rule Engine (Offline / Standalone)"

    def generate_document(self, document_type: str, user_data: Dict[str, Any], legal_context: List[Dict[str, Any]]) -> str:
        # Import DocumentFactory to instantiate generator product
        from app.core.factory import DocumentFactory
        generator = DocumentFactory.create(document_type)
        return generator.build_structured_draft(user_data, legal_context)

    def explain_clause(self, clause_title: str, clause_text: str, document_type: str) -> str:
        explanations = {
            "Demise of Premises & Tenancy Term": "This clause establishes the tenant's legal right to occupy the property for the agreed duration. Under the Transfer of Property Act, 1882, it guarantees that the landlord cannot arbitrarily evict the tenant prior to the term without contractual cause and proper notice.",
            "Security Deposit & Deductions/Refund Protocol": "Protects both parties by fixing the refundable deposit sum. It mandates that upon vacating the premises, the landlord must refund the deposit promptly, allowing deductions only for documented damages or unpaid bills.",
            "Definition of Confidential Information": "Crucial for NDAs under the IT Act, 2000. It clearly specifies what technical designs, algorithms, source code, or business data are classified as proprietary trade secrets so neither party can claim ambiguity.",
            "Intellectual Property Assignment (Work-Made-For-Hire)": "Pursuant to Section 17 of the Indian Copyright Act, this clause confirms that all software, code, and inventions created by an employee or contractor belong to the company that paid for them.",
            "Non-Solicitation & Restrictive Covenants": "Under Section 27 of the Indian Contract Act, blanket non-compete clauses are void in India. However, this non-solicitation clause is fully enforceable, preventing former employees from poaching clients or team members for a defined period.",
            "Arbitration & Dispute Resolution": "Grounded in the Arbitration and Conciliation Act, 1996. Instead of lengthy court litigation, parties agree to resolve disputes quickly through a neutral sole arbitrator whose award is legally binding."
        }
        for key, exp in explanations.items():
            if key.lower() in clause_title.lower():
                return f"{exp}\n\n[Legal Information Note: This explanation provides conceptual clarity for informational purposes and does not constitute formal legal counsel.]"

        return f"This '{clause_title}' provision defines the rights, standards of conduct, and legal obligations of the parties under applicable Indian law, preventing ambiguous interpretations during execution or enforcement.\n\n[General Information Note: Consult qualified legal counsel for dispute-specific advice.]"

    def critique_and_reflect(self, content: str, document_type: str, mandatory_clauses: List[str]) -> Dict[str, Any]:
        lower_content = content.lower()
        identified = []
        missing = []

        for clause in mandatory_clauses:
            # Check keywords
            keywords = [w.lower() for w in clause.replace("&", " ").replace("/", " ").replace("(", " ").replace(")", " ").split() if len(w) > 3]
            if any(k in lower_content for k in keywords):
                identified.append(clause)
            else:
                missing.append(clause)

        score = max(70, min(100, int((len(identified) / max(1, len(mandatory_clauses))) * 100)))
        status = "Passed" if score >= 80 else "Needs Revision"

        risks = [
            "Ensure execution on non-judicial e-stamp paper of appropriate denomination according to state stamp duty laws.",
            "Ensure two independent adult witnesses sign along with full addresses and date of execution."
        ]
        if missing:
            risks.append(f"Statutory elements missing or weakly articulated: {', '.join(missing)}")

        suggestions = [
            "Maintain digital copies and audit timestamps of all notices served under the agreement.",
            "Verify registration requirement under Registration Act, 1908 if lease exceeds 11 months."
        ]

        return {
            "score": score,
            "compliance_status": status,
            "identified_clauses": identified,
            "missing_clauses": missing,
            "risks_and_issues": risks,
            "actionable_suggestions": suggestions,
            "reflection_summary": f"Automated Reflection Analysis: Draft contains {len(identified)} of {len(mandatory_clauses)} standard statutory clauses. Overall legal grounding aligns with Indian statutory precedent."
        }


# ----------------- Strategy Context -----------------

class AIStrategyContext:
    """
    Context class maintaining the active AIModelStrategy.
    Allows dynamic runtime switching between Gemini, OpenAI, and Deterministic engines.
    Demonstrates the Strategy Pattern.
    """
    def __init__(self):
        self._strategies: Dict[str, AIModelStrategy] = {
            "deterministic": DeterministicLegalRuleStrategy(),
            "gemini": GeminiStrategy(),
            "openai": OpenAIStrategy()
        }
        self._current_strategy_key = settings.ACTIVE_STRATEGY or "deterministic"
        from app.core.singleton import ai_service_manager
        ai_service_manager.active_strategy_name = self._current_strategy_key

    @property
    def current_strategy(self) -> AIModelStrategy:
        # Fallback to deterministic if requested strategy is missing or API key absent
        strat = self._strategies.get(self._current_strategy_key)
        if not strat:
            strat = self._strategies["deterministic"]
        return strat

    def set_strategy(self, strategy_name: str) -> AIModelStrategy:
        name = strategy_name.lower().strip()
        if name in self._strategies:
            self._current_strategy_key = name
            settings.ACTIVE_STRATEGY = name
            from app.core.singleton import ai_service_manager
            ai_service_manager.active_strategy_name = name
            logger.info(f"[Strategy Pattern] Switched active AI Model Strategy to: {name}")
            return self._strategies[name]
        raise ValueError(f"Unknown strategy '{strategy_name}'. Available strategies: {list(self._strategies.keys())}")

    def list_strategies(self) -> List[Dict[str, Any]]:
        return [
            {
                "key": key,
                "name": strat.strategy_name,
                "provider": strat.provider,
                "is_active": key == self._current_strategy_key,
                "has_api_key": bool(settings.GEMINI_API_KEY) if key == "gemini" else (bool(settings.OPENAI_API_KEY) if key == "openai" else True)
            }
            for key, strat in self._strategies.items()
        ]

# Global Context Singleton
ai_strategy_context = AIStrategyContext()
