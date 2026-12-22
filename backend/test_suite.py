import unittest
from app.core.factory import DocumentFactory
from app.core.strategy import ai_strategy_context
from app.core.singleton import ai_service_manager
from app.core.observer import document_subject, history_observer
from app.core.rag import vector_store
from app.core.reflection import reflection_service
from app.core.exporter import document_exporter
from app.core.tools import legal_tools

class TestLegalDocumentationAssistant(unittest.TestCase):

    def test_01_factory_pattern_creates_all_five_types(self):
        types = [
            "Rental Agreement",
            "Non-Disclosure Agreement (NDA)",
            "Employment Contract",
            "Service Agreement",
            "Partnership Agreement"
        ]
        for t in types:
            generator = DocumentFactory.create(t)
            self.assertEqual(generator.document_type, t)
            self.assertGreater(len(generator.required_fields), 5)
            self.assertGreater(len(generator.mandatory_statutory_clauses), 4)
        print("[PASS] Test 1: Factory Pattern instantiated all 5 concrete generators successfully.")

    def test_02_strategy_pattern_switching(self):
        ai_strategy_context.set_strategy("deterministic")
        self.assertEqual(ai_strategy_context.current_strategy.strategy_name, "deterministic")
        
        # Test generation with deterministic strategy
        generator = DocumentFactory.create("Rental Agreement")
        sample_input = {
            "landlord_name": "Ramesh Sharma",
            "tenant_name": "Vignesh S",
            "monthly_rent": 35000,
            "property_address": "Indiranagar, Bengaluru"
        }
        draft = ai_strategy_context.current_strategy.generate_document(
            "Rental Agreement", sample_input, []
        )
        self.assertIn("RESIDENTIAL RENTAL AGREEMENT", draft)
        self.assertIn("Ramesh Sharma", draft)
        print("[PASS] Test 2: Strategy Pattern operates and generates draft seamlessly.")

    def test_03_observer_pattern_event_dispatch(self):
        from app.database import db_manager, Document
        db = db_manager.get_session()
        test_doc = Document(document_type="Rental Agreement", title="Observer Test Doc", current_content="Sample text")
        db.add(test_doc)
        db.commit()
        db.refresh(test_doc)

        initial_count = len(history_observer.in_memory_event_history)
        document_subject.notify("DOCUMENT_UPDATED", test_doc.id, {"summary": "Unit test modification", "content": "Test text"})
        self.assertEqual(len(history_observer.in_memory_event_history), initial_count + 1)
        latest = history_observer.in_memory_event_history[-1]
        self.assertEqual(latest["event_type"], "DOCUMENT_UPDATED")
        self.assertEqual(latest["document_id"], test_doc.id)
        
        db.delete(test_doc)
        db.commit()
        db.close()
        print("[PASS] Test 3: Observer Pattern dispatches events to registered observers.")

    def test_04_singleton_pattern_identity(self):
        from app.core.singleton import AIServiceManager
        inst1 = AIServiceManager()
        inst2 = AIServiceManager()
        self.assertIs(inst1, inst2)
        self.assertEqual(id(inst1), id(inst2))
        print("[PASS] Test 4: Singleton Pattern guarantees single memory instance.")

    def test_05_rag_semantic_search(self):
        results = vector_store.search("tenancy notice period lease termination", top_k=2)
        self.assertGreater(len(results), 0)
        found_acts = [r["act"] for r in results]
        self.assertTrue(any("Transfer of Property" in a or "Contract" in a for a in found_acts))
        print(f"[PASS] Test 5: RAG vector store retrieved: {results[0]['act']} ({results[0]['section']}).")

    def test_06_reflection_and_clause_repair(self):
        sample_draft = "This is a basic lease without termination notice."
        critique = reflection_service.review_draft("Rental Agreement", sample_draft)
        self.assertIn("score", critique)
        self.assertIn("missing_clauses", critique)
        suggested = reflection_service.suggest_missing_clause_text(
            "Rental Agreement", "Termination, Notice Period & Handover of Vacant Possession"
        )
        self.assertIn("TERMINATION", suggested)
        print("[PASS] Test 6: Reflection pattern evaluated compliance and generated clause repair.")

    def test_07_pdf_and_docx_exporters(self):
        pdf_buf = document_exporter.export_to_pdf("Unit Test Agreement", "1. TEST CLAUSE\nThis is a test paragraph.")
        self.assertGreater(pdf_buf.getbuffer().nbytes, 500)

        docx_buf = document_exporter.export_to_docx("Unit Test Agreement", "1. TEST CLAUSE\nThis is a test paragraph.")
        self.assertGreater(docx_buf.getbuffer().nbytes, 500)
        print("[PASS] Test 7: ReportLab PDF and python-docx DOCX exporters generated valid byte buffers.")

    def test_08_jwt_authentication_roundtrip(self):
        from app.auth import create_access_token, get_current_user_id, get_password_hash, verify_password
        hashed = get_password_hash("test-sample-input")
        self.assertTrue(verify_password("test-sample-input", hashed))
        token = create_access_token({"sub": 42, "email": "test@example.com", "role": "user"})
        decoded_user_id = get_current_user_id(token)
        self.assertEqual(decoded_user_id, 42)
        print("[PASS] Test 8: JWT authentication token creation and verification round-trip succeeded.")

    def test_09_ground_truth_benchmark_validation(self):
        from app.core.benchmark import benchmark_validator
        generator = DocumentFactory.create("Rental Agreement")
        sample_input = {
            "landlord_name": "Ramesh Sharma",
            "tenant_name": "Vignesh S",
            "monthly_rent": 35000,
            "property_address": "Indiranagar, Bengaluru"
        }
        draft = generator.build_structured_draft(sample_input, [])
        report = benchmark_validator.validate_against_real_document("Rental Agreement", draft, sample_input)
        self.assertIn("composite_validity_score", report)
        self.assertGreater(report["composite_validity_score"], 50)
        print(f"[PASS] Test 9: Ground truth benchmark validation scored {report['composite_validity_score']}/100.")

if __name__ == "__main__":
    unittest.main()
