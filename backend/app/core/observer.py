from abc import ABC, abstractmethod
import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any
from app.database import db_manager, DocumentVersion, ObserverLog

logger = logging.getLogger(__name__)

class DocumentObserver(ABC):
    """Observer interface defining the contract for event listeners."""
    @abstractmethod
    def update(self, event_type: str, document_id: int, payload: Dict[str, Any]):
        pass

class StorageObserver(DocumentObserver):
    """
    Observer responsible for persistent version snapshots upon document changes.
    Demonstrates separation of concerns: Generator does not care how storage works.
    """
    def update(self, event_type: str, document_id: int, payload: Dict[str, Any]):
        if event_type in ["DOCUMENT_CREATED", "DOCUMENT_UPDATED"]:
            db = db_manager.get_session()
            try:
                content = payload.get("content", "")
                summary = payload.get("summary", "Document updated")
                # Count current versions
                v_count = db.query(DocumentVersion).filter(DocumentVersion.document_id == document_id).count()
                now = datetime.now(timezone.utc)
                new_version = DocumentVersion(
                    document_id=document_id,
                    version_number=v_count + 1,
                    content=content,
                    change_summary=summary,
                    created_at=now
                )
                db.add(new_version)
                
                # Log observer execution in DB
                log_entry = ObserverLog(
                    document_id=document_id,
                    event_type=event_type,
                    observer_name="StorageObserver",
                    payload_json=json.dumps({"version": v_count + 1, "bytes": len(content)}),
                    timestamp=now
                )
                db.add(log_entry)
                db.commit()
                logger.info(f"[StorageObserver] Recorded Version {v_count + 1} for Document #{document_id}")
            except Exception as e:
                db.rollback()
                logger.error(f"[StorageObserver Error]: {e}")
            finally:
                db.close()

class HistoryObserver(DocumentObserver):
    """
    Observer responsible for maintaining audit trails, change summaries,
    and revision logs.
    """
    def __init__(self):
        self.in_memory_event_history: List[Dict[str, Any]] = []

    def update(self, event_type: str, document_id: int, payload: Dict[str, Any]):
        now = datetime.now(timezone.utc)
        event_record = {
            "observer": "HistoryObserver",
            "event_type": event_type,
            "document_id": document_id,
            "summary": payload.get("summary", "State transition"),
            "timestamp": now.isoformat(),
            "actor": payload.get("actor", "system")
        }
        self.in_memory_event_history.append(event_record)
        if len(self.in_memory_event_history) > 100:
            self.in_memory_event_history.pop(0)

        db = db_manager.get_session()
        try:
            log_entry = ObserverLog(
                document_id=document_id,
                event_type=event_type,
                observer_name="HistoryObserver",
                payload_json=json.dumps(event_record),
                timestamp=now
            )
            db.add(log_entry)
            db.commit()
            logger.info(f"[HistoryObserver] Dispatched audit trail event for Document #{document_id}")
        except Exception as e:
            db.rollback()
            logger.error(f"[HistoryObserver Error]: {e}")
        finally:
            db.close()

class AuditNotificationObserver(DocumentObserver):
    """
    Observer simulating notification broadcast, compliance alerts, and webhooks.
    """
    def __init__(self):
        self.notifications: List[Dict[str, Any]] = []

    def update(self, event_type: str, document_id: int, payload: Dict[str, Any]):
        now = datetime.now(timezone.utc)
        msg = f"Alert: Document #{document_id} triggered {event_type} - {payload.get('summary', 'Notice')}"
        notification_item = {
            "observer": "AuditNotificationObserver",
            "document_id": document_id,
            "message": msg,
            "timestamp": now.isoformat()
        }
        self.notifications.append(notification_item)
        logger.info(f"[AuditNotificationObserver] {msg}")

class DocumentSubject:
    """
    The Subject in the Observer Pattern.
    Maintains subscriber list and broadcasts state change notifications.
    """
    def __init__(self):
        self._observers: List[DocumentObserver] = []

    def attach(self, observer: DocumentObserver):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: DocumentObserver):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_type: str, document_id: int, payload: Dict[str, Any]):
        """Notifies all attached observers synchronously."""
        for observer in self._observers:
            try:
                observer.update(event_type, document_id, payload)
            except Exception as e:
                logger.error(f"Error executing observer {observer.__class__.__name__}: {e}")

# Global subject initialized with standard observers
document_subject = DocumentSubject()
storage_observer = StorageObserver()
history_observer = HistoryObserver()
audit_observer = AuditNotificationObserver()

document_subject.attach(storage_observer)
document_subject.attach(history_observer)
document_subject.attach(audit_observer)
