import json
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db, Document, DocumentVersion, ReviewAudit, ObserverLog
from app.auth import get_current_user_id
from app.core.factory import DocumentFactory
from app.core.prompt_chain import prompt_chain_pipeline
from app.core.observer import document_subject
from app.core.strategy import ai_strategy_context
from app.core.reflection import reflection_service
from app.core.tools import legal_tools
from app.core.exporter import document_exporter
from app.core.singleton import ai_service_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["Documents"])

class ValidateInputRequest(BaseModel):
    document_type: str
    input_data: Dict[str, Any]

class GenerateDocumentRequest(BaseModel):
    document_type: str
    input_data: Dict[str, Any]
    title: Optional[str] = None

class UpdateDocumentRequest(BaseModel):
    content: str
    change_summary: Optional[str] = "Manual user revision"

class ExplainClauseRequest(BaseModel):
    document_type: str
    clause_title: str
    clause_text: str

class MissingClauseRequest(BaseModel):
    document_type: str
    clause_name: str

@router.get("/types")
def get_document_types():
    """Returns all 5 legal document definitions created by the DocumentFactory."""
    return {
        "success": True,
        "factory": "DocumentFactory",
        "supported_documents": DocumentFactory.list_supported_documents()
    }

@router.post("/validate")
def validate_fields(req: ValidateInputRequest):
    """Pre-flight validation to avoid unnecessary AI calls."""
    try:
        res = legal_tools.validate_required_fields(req.document_type, req.input_data)
        return {"success": True, "validation": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/generate")
def generate_document(req: GenerateDocumentRequest, db: Session = Depends(get_db), user_id: Optional[int] = Depends(get_current_user_id)):
    """
    Executes the 5-step Prompt Chaining Pipeline with RAG, Strategy, and Reflection.
    Notifies Observers upon completion.
    """
    try:
        pipeline_output = prompt_chain_pipeline.execute_chain(
            document_type=req.document_type,
            user_data=req.input_data
        )

        title = req.title or f"{req.document_type} - {req.input_data.get('tenant_name') or req.input_data.get('receiving_party') or req.input_data.get('employee_name') or req.input_data.get('client_name') or req.input_data.get('firm_name') or 'Draft'}"

        # Persist Document record
        doc = Document(
            user_id=user_id,
            document_type=req.document_type,
            title=title,
            status="draft",
            input_data_json=json.dumps(req.input_data),
            current_content=pipeline_output["content"]
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # Store reflection review audit
        critique = pipeline_output.get("critique", {})
        review_entry = ReviewAudit(
            document_id=doc.id,
            score=critique.get("score", 85),
            issues_json=json.dumps(critique.get("risks_and_issues", [])),
            suggestions_json=json.dumps(critique.get("actionable_suggestions", [])),
            missing_clauses_json=json.dumps(critique.get("missing_clauses", [])),
            reflection_notes=critique.get("reflection_summary", "")
        )
        db.add(review_entry)
        db.commit()

        # Notify Observers (StorageObserver, HistoryObserver, AuditObserver)
        document_subject.notify(
            event_type="DOCUMENT_CREATED",
            document_id=doc.id,
            payload={
                "content": doc.current_content,
                "summary": f"Initial AI generation via {pipeline_output.get('active_strategy')} strategy",
                "actor": f"User #{user_id}" if user_id else "Guest"
            }
        )

        return {
            "success": True,
            "document_id": doc.id,
            "title": doc.title,
            "content": doc.current_content,
            "chain_trace": pipeline_output["chain_trace"],
            "retrieved_statutes": pipeline_output["retrieved_statutes"],
            "critique": critique,
            "active_strategy": pipeline_output["active_strategy"]
        }

    except Exception as e:
        logger.error(f"Generation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
def list_user_documents(db: Session = Depends(get_db), user_id: Optional[int] = Depends(get_current_user_id)):
    """Lists saved documents."""
    query = db.query(Document)
    if user_id:
        query = query.filter(Document.user_id == user_id)
    docs = query.order_by(Document.updated_at.desc()).limit(20).all()
    return [
        {
            "id": d.id,
            "title": d.title,
            "document_type": d.document_type,
            "status": d.status,
            "created_at": d.created_at.isoformat() if d.created_at else None,
            "updated_at": d.updated_at.isoformat() if d.updated_at else None
        }
        for d in docs
    ]

@router.get("/{document_id}")
def get_document_details(document_id: int, db: Session = Depends(get_db)):
    """Retrieves document text, versions, reflection audit, and observer logs."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    versions = db.query(DocumentVersion).filter(DocumentVersion.document_id == document_id).order_by(DocumentVersion.version_number.desc()).all()
    latest_review = db.query(ReviewAudit).filter(ReviewAudit.document_id == document_id).order_by(ReviewAudit.created_at.desc()).first()
    logs = db.query(ObserverLog).filter(ObserverLog.document_id == document_id).order_by(ObserverLog.timestamp.desc()).limit(15).all()

    critique_data = {}
    if latest_review:
        critique_data = {
            "score": latest_review.score,
            "risks_and_issues": json.loads(latest_review.issues_json or "[]"),
            "actionable_suggestions": json.loads(latest_review.suggestions_json or "[]"),
            "missing_clauses": json.loads(latest_review.missing_clauses_json or "[]"),
            "reflection_summary": latest_review.reflection_notes
        }

    return {
        "id": doc.id,
        "title": doc.title,
        "document_type": doc.document_type,
        "status": doc.status,
        "content": doc.current_content,
        "input_data": json.loads(doc.input_data_json or "{}"),
        "created_at": doc.created_at.isoformat() if doc.created_at else None,
        "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
        "critique": critique_data,
        "versions": [
            {"version_number": v.version_number, "change_summary": v.change_summary, "created_at": v.created_at.isoformat() if v.created_at else None}
            for v in versions
        ],
        "observer_logs": [
            {"event_type": l.event_type, "observer_name": l.observer_name, "payload": json.loads(l.payload_json or "{}"), "timestamp": l.timestamp.isoformat() if l.timestamp else None}
            for l in logs
        ]
    }

@router.put("/{document_id}")
def update_document_content(document_id: int, req: UpdateDocumentRequest, db: Session = Depends(get_db), user_id: Optional[int] = Depends(get_current_user_id)):
    """
    Updates document content and fires the Observer Pattern.
    StorageObserver saves a new version and HistoryObserver creates audit logs.
    """
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    doc.current_content = req.content
    db.commit()
    db.refresh(doc)

    # Notify Observer Subject
    document_subject.notify(
        event_type="DOCUMENT_UPDATED",
        document_id=doc.id,
        payload={
            "content": req.content,
            "summary": req.change_summary,
            "actor": f"User #{user_id}" if user_id else "Editor"
        }
    )

    return {"success": True, "message": "Document updated and observer events dispatched.", "document_id": doc.id}

@router.post("/explain-clause")
def explain_clause(req: ExplainClauseRequest):
    """Invokes Strategy Pattern to generate layperson explanation of a legal clause."""
    try:
        strategy = ai_strategy_context.current_strategy
        explanation = strategy.explain_clause(req.clause_title, req.clause_text, req.document_type)
        ai_service_manager.total_explanations += 1
        ai_service_manager.log_action("CLAUSE_EXPLAINED", {
            "document_type": req.document_type,
            "clause_title": req.clause_title,
            "strategy": strategy.strategy_name
        })
        return {
            "success": True,
            "clause_title": req.clause_title,
            "explanation": explanation,
            "strategy_used": strategy.strategy_name
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/suggest-clause")
def suggest_missing_clause(req: MissingClauseRequest):
    """Provides tailored statutory clause text to plug identified gaps."""
    clause_text = reflection_service.suggest_missing_clause_text(req.document_type, req.clause_name)
    return {
        "success": True,
        "clause_name": req.clause_name,
        "suggested_text": clause_text
    }

@router.get("/{document_id}/export")
def export_document(document_id: int, format: str = Query("pdf", pattern="^(pdf|docx)$"), db: Session = Depends(get_db)):
    """Exports legal document to professionally formatted PDF or DOCX."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    safe_filename = "".join(c for c in doc.title if c.isalnum() or c in (" ", "_", "-")).rstrip().replace(" ", "_")

    if format == "pdf":
        pdf_stream = document_exporter.export_to_pdf(doc.title, doc.current_content)
        document_subject.notify("DOCUMENT_EXPORTED", doc.id, {"format": "PDF", "summary": "Exported to PDF"})
        return Response(
            content=pdf_stream.getvalue(),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{safe_filename}.pdf"'}
        )
    else:
        docx_stream = document_exporter.export_to_docx(doc.title, doc.current_content)
        document_subject.notify("DOCUMENT_EXPORTED", doc.id, {"format": "DOCX", "summary": "Exported to DOCX"})
        return Response(
            content=docx_stream.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{safe_filename}.docx"'}
        )

@router.get("/benchmarks/list")
def list_real_benchmarks():
    """Returns catalog of authentic registered legal benchmarks."""
    from app.core.benchmark import benchmark_validator
    return {
        "success": True,
        "benchmarks": benchmark_validator.list_all_benchmarks()
    }

@router.post("/{document_id}/benchmark-validate")
def validate_against_real_benchmark(document_id: int, db: Session = Depends(get_db)):
    """
    Ground Truth Validation:
    Compares generated document against real registered benchmark contract.
    Returns semantic similarity, clause coverage, entity audit, and statutory grounding.
    """
    from app.core.benchmark import benchmark_validator
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    inputs = json.loads(doc.input_data_json or "{}")
    report = benchmark_validator.validate_against_real_document(
        document_type=doc.document_type,
        generated_text=doc.current_content,
        user_inputs=inputs
    )

    return {
        "success": True,
        "document_id": doc.id,
        "validation_report": report
    }
