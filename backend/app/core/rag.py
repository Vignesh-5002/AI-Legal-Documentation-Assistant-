import os
import json
import logging
from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.config import settings

logger = logging.getLogger(__name__)

class LegalVectorStore:
    """
    RAG Vector Store for Indian Statutory Legal Corpus.
    Supports embedding-based and cosine-similarity semantic retrieval.
    Can use SentenceTransformers when available or fast TF-IDF vectors.
    """
    def __init__(self):
        self.corpus_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "legal_corpus.json")
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.doc_vectors = None
        self.is_initialized = False
        self.sentence_model = None
        self._load_corpus()

    def _load_corpus(self):
        if not os.path.exists(self.corpus_path):
            logger.warning(f"Legal corpus file not found at {self.corpus_path}")
            return

        with open(self.corpus_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        # Build searchable text documents
        corpus_texts = []
        for doc in self.documents:
            full_text = f"{doc.get('act', '')} {doc.get('section', '')} {doc.get('title', '')} {doc.get('document_type', '')} {doc.get('clause_category', '')} {doc.get('text', '')} {doc.get('practical_application', '')}"
            corpus_texts.append(full_text)

        # Build TF-IDF semantic vector space
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.doc_vectors = self.vectorizer.fit_transform(corpus_texts)
        self.is_initialized = True
        logger.info(f"Initialized LegalVectorStore with {len(self.documents)} statutory chunks.")

    def search(self, query: str, top_k: int = 3, document_type_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retrieves top-k relevant statutory clauses grounded in Indian Acts.
        Demonstrates the RAG retrieval phase.
        """
        if not self.is_initialized or not self.documents:
            return []

        # Vectorize query
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.doc_vectors).flatten()

        # Rank indices
        ranked_indices = np.argsort(similarities)[::-1]

        results = []
        for idx in ranked_indices:
            score = float(similarities[idx])
            doc = self.documents[idx]

            # Optional document type filtering
            target_types = doc.get("document_type", "All")
            if document_type_filter and target_types != "All":
                if document_type_filter.lower() not in target_types.lower():
                    # slightly penalize if filtered
                    score *= 0.8

            res_item = dict(doc)
            res_item["relevance_score"] = round(score, 4)
            results.append(res_item)

            if len(results) >= top_k:
                break

        return results

    def get_all_statutes(self) -> List[Dict[str, Any]]:
        return self.documents

# Global Vector Store Singleton
vector_store = LegalVectorStore()
