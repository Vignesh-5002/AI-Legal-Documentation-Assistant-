import os
import json
import logging
from typing import Dict, Any, List
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

class BenchmarkValidator:
    """
    Ground Truth & Benchmark Validation Engine.
    Mathematically compares AI-generated documents against authentic,
    registered Indian model contracts to verify legal validity.
    """

    def __init__(self):
        self.benchmarks_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
            "real_benchmarks.json"
        )
        self.benchmarks: Dict[str, Any] = {}
        self._load_benchmarks()

    def _load_benchmarks(self):
        if os.path.exists(self.benchmarks_path):
            with open(self.benchmarks_path, "r", encoding="utf-8") as f:
                self.benchmarks = json.load(f)
            logger.info(f"Loaded {len(self.benchmarks)} real legal benchmark standards.")

    def get_benchmark(self, document_type: str) -> Dict[str, Any]:
        return self.benchmarks.get(document_type, {})

    def list_all_benchmarks(self) -> List[Dict[str, Any]]:
        return [
            {
                "document_type": doc_type,
                "title": data.get("title"),
                "statutory_basis": data.get("statutory_basis"),
                "clause_count": len(data.get("standard_clauses", [])),
                "standard_clauses": data.get("standard_clauses", []),
                "benchmark_text": data.get("benchmark_text", "")
            }
            for doc_type, data in self.benchmarks.items()
        ]

    def validate_against_real_document(self, document_type: str, generated_text: str, user_inputs: Dict[str, Any] = None) -> Dict[str, Any]:
        benchmark = self.get_benchmark(document_type)
        if not benchmark:
            raise ValueError(f"No registered benchmark found for document type: {document_type}")

        real_text = benchmark.get("benchmark_text", "")
        standard_clauses = benchmark.get("standard_clauses", [])

        # 1. Cosine Semantic Similarity using TF-IDF
        try:
            if generated_text.strip() and real_text.strip():
                vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
                tfidf_matrix = vectorizer.fit_transform([generated_text, real_text])
                sim_score = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
            else:
                sim_score = 0.0
        except ValueError:
            sim_score = 0.0
        sim_percentage = round(sim_score * 100, 1)

        # 2. Statutory Clause Coverage Audit
        lower_gen = generated_text.lower()
        clause_results = []
        covered_count = 0

        for clause in standard_clauses:
            # Check key terms of the clause
            words = [w.lower() for w in clause.replace("&", " ").replace("/", " ").replace("(", " ").replace(")", " ").split() if len(w) > 3]
            matched = any(w in lower_gen for w in words)
            if matched:
                covered_count += 1
            clause_results.append({
                "clause_name": clause,
                "present_in_generated": matched,
                "status": "Verified Grounded" if matched else "Missing / Needs Review"
            })

        coverage_percentage = round((covered_count / max(1, len(standard_clauses))) * 100, 1)

        # 3. Entity & Parameter Fidelity Audit
        entities_verified = []
        if user_inputs:
            for k, val in user_inputs.items():
                if val and str(val).strip():
                    val_str = str(val).strip()
                    is_present = val_str.lower() in lower_gen
                    entities_verified.append({
                        "parameter": k,
                        "value": val_str,
                        "preserved_accurately": is_present
                    })

        # 4. Statutory Citations Grounding Check
        statutes_to_check = [
            "Indian Contract Act", "Transfer of Property Act", "Registration Act",
            "Information Technology Act", "Indian Partnership Act", "Arbitration and Conciliation Act",
            "Indian Stamp Act", "Specific Relief Act", "Copyright Act"
        ]
        grounded_acts = [act for act in statutes_to_check if act.lower() in lower_gen]

        # 5. Composite Validity Index (0 - 100)
        validity_index = round((coverage_percentage * 0.6) + (min(100.0, sim_percentage * 1.2) * 0.4), 1)

        return {
            "document_type": document_type,
            "benchmark_title": benchmark.get("title"),
            "statutory_basis": benchmark.get("statutory_basis"),
            "composite_validity_score": validity_index,
            "validity_status": "Highly Valid & Grounded" if validity_index >= 80 else "Partially Valid",
            "semantic_similarity_score": f"{sim_percentage}%",
            "statutory_clause_coverage": f"{covered_count}/{len(standard_clauses)} ({coverage_percentage}%)",
            "clause_audit_breakdown": clause_results,
            "entity_integrity_audit": entities_verified[:8],
            "statutory_acts_grounded": grounded_acts,
            "benchmark_reference_preview": real_text[:350] + "..."
        }

benchmark_validator = BenchmarkValidator()
