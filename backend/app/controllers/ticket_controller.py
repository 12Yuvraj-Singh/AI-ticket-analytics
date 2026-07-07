import datetime
import os
import json
import time
from typing import Dict, Any, List, Optional
from fastapi import HTTPException, UploadFile, BackgroundTasks

from ..database.connection import tickets_col, kb_col
from ..schemas.schemas import TicketCreate, TicketUpdate

# AI services & Utils
from ..services.ocr_service import OCRService
from ..services.nlp_service import NLPService
from ..services.log_service import LogService
from ..services.classification_service import ClassificationService
from ..services.rag_service import RAGService
from ..services.escalation_service import EscalationService
from ..utils.redis_cache import cache_instance

class TicketController:
    @staticmethod
    def get_next_ticket_id() -> int:
        all_tix = list(tickets_col.find())
        if not all_tix:
            return 1001
        ids = [int(t.get("ticketId", 1000)) for t in all_tix]
        return max(ids) + 1

    @classmethod
    async def create_ticket(cls, company: str, email: str, title: str, description: str, attachment: Optional[UploadFile] = None, background_tasks: BackgroundTasks = None) -> Dict[str, Any]:
        """
        Saves ticket immediately as 'Processing', then runs the AI pipeline asynchronously in a background task.
        Checks local Redis cache first for sub-millisecond suggestions.
        """
        ticket_id = cls.get_next_ticket_id()
        
        # Check Cache first
        cache_key = f"{title} {description}"
        cached_result = cache_instance.get(cache_key)
        
        if cached_result:
            # Return cached response instantly
            ticket_doc = {
                "ticketId": ticket_id,
                "company": company,
                "email": email,
                "title": title,
                "description": description,
                "category": cached_result["category"],
                "priority": cached_result["priority"],
                "confidence": cached_result["confidence"],
                "status": cached_result["status"],
                "solution": cached_result["solution"],
                "createdAt": datetime.datetime.utcnow().isoformat(),
                "originalText": cache_key,
                "normalizedText": cached_result.get("normalizedText", cache_key),
                "language": cached_result.get("language", "English"),
                "error_code": cached_result.get("error_code"),
                "device": cached_result.get("device", "Unknown"),
                "operating_system": cached_result.get("operating_system", "Unknown"),
                "application": cached_result.get("application", "Unknown"),
                "kb_article_id": cached_result.get("kb_article_id", "KB-101")
            }
            result = tickets_col.insert_one(ticket_doc)
            ticket_doc["_id"] = str(result.inserted_id)
            return ticket_doc

        # Save attachment to temporary folder
        file_path = None
        if attachment:
            os.makedirs("uploads", exist_ok=True)
            file_path = os.path.join("uploads", attachment.filename)
            with open(file_path, "wb") as f:
                f.write(await attachment.read())

        # Ingest with 'Processing' state
        ticket_doc = {
            "ticketId": ticket_id,
            "company": company,
            "email": email,
            "title": title,
            "description": description,
            "category": "Pending",
            "priority": "Medium",
            "confidence": 0.0,
            "status": "Processing",
            "solution": "AI Ingestion pipeline running in background...",
            "createdAt": datetime.datetime.utcnow().isoformat(),
            "originalText": cache_key,
            "normalizedText": cache_key,
            "language": "English",
            "error_code": None,
            "device": "Unknown",
            "operating_system": "Unknown",
            "application": "Unknown",
            "kb_article_id": "KB-N/A"
        }
        
        result = tickets_col.insert_one(ticket_doc)
        ticket_doc["_id"] = str(result.inserted_id)

        # Offload AI pipeline to Background Task
        if background_tasks:
            background_tasks.add_task(
                cls._async_pipeline_task, 
                ticket_doc["_id"], 
                title, 
                description, 
                file_path
            )
        else:
            # Sync fallback
            cls._sync_pipeline(ticket_doc["_id"], title, description, file_path)
            ticket_doc = tickets_col.find_one({"_id": ticket_doc["_id"]})
            ticket_doc["_id"] = str(ticket_doc["_id"])

        return ticket_doc

    @classmethod
    def _sync_pipeline(cls, doc_id: str, title: str, description: str, file_path: Optional[str]):
        """
        Runs AI Ingestion pipeline synchronously.
        """
        ocr_text = None
        log_text = None
        
        if file_path:
            filename_lower = os.path.basename(file_path).lower()
            if filename_lower.endswith((".png", ".jpg", ".jpeg")):
                ocr_text = OCRService.extract_text(file_path)
            elif filename_lower.endswith((".log", ".txt", ".json")):
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    log_content = f.read()
                log_data = LogService.parse_log(log_content)
                log_text = f"Parsed Log Info: {json.dumps(log_data)}"

        raw_full_text = f"{title} {description}"
        if ocr_text:
            raw_full_text += f" {ocr_text}"
        if log_text:
            raw_full_text += f" {log_text}"

        cleaned_text = NLPService.clean_text(raw_full_text)
        entities = NLPService.extract_entities(cleaned_text)
        lang = NLPService.detect_language(raw_full_text)

        classification = ClassificationService.classify(title, cleaned_text)
        category = classification["category"]
        priority = classification["priority"]
        confidence = classification["confidence"]
        department = classification["department"]

        rag_data = RAGService.resolve(title, cleaned_text, category)
        suggested_solution = rag_data["solution"]
        kb_id = rag_data["kb"]
        
        if rag_data["confidence"] > confidence:
            confidence = int((confidence + rag_data["confidence"]) / 2)

        escalation = EscalationService.process(category, confidence, department)
        status = escalation["status"]
        if status == "Escalated":
            suggested_solution = f"{suggested_solution}\n\n*Ticket Escalated to: {escalation['assigned_engineer']}*"

        updates = {
            "category": category,
            "priority": priority,
            "confidence": float(confidence),
            "status": status,
            "solution": suggested_solution,
            "originalText": raw_full_text,
            "normalizedText": cleaned_text,
            "language": lang,
            "error_code": entities["error_code"],
            "device": entities["device"],
            "operating_system": entities["operating_system"],
            "application": entities["application"],
            "kb_article_id": kb_id
        }

        tickets_col.update_one({"_id": doc_id}, {"$set": updates})
        
        # Cache the result for future queries
        cache_instance.set(f"{title} {description}", updates)

    @classmethod
    def _async_pipeline_task(cls, doc_id: str, title: str, description: str, file_path: Optional[str]):
        """
        Target function for async background thread workers.
        """
        try:
            # Simulate processing time delay for background work transparency
            time.sleep(1.5)
            cls._sync_pipeline(doc_id, title, description, file_path)
            print(f"[BACKGROUND TASK] Completed processing ticket ID {doc_id}.")
        except Exception as e:
            print(f"[BACKGROUND TASK ERROR] Failed processing ticket ID {doc_id}: {str(e)}")

    @staticmethod
    def get_tickets(status: Optional[str] = None, priority: Optional[str] = None) -> List[Dict[str, Any]]:
        query = {}
        if status and status != "all":
            query["status"] = status
        if priority and priority != "all":
            query["priority"] = priority
            
        tix = tickets_col.find(query)
        for t in tix:
            t["_id"] = str(t["_id"])
        return sorted(tix, key=lambda x: x.get("createdAt", ""), reverse=True)

    @staticmethod
    def get_ticket(ticket_id_str: str) -> Dict[str, Any]:
        query = {}
        if ticket_id_str.isdigit():
            query["ticketId"] = int(ticket_id_str)
        else:
            query["_id"] = ticket_id_str

        ticket = tickets_col.find_one(query)
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        ticket["_id"] = str(ticket["_id"])
        return ticket

    @staticmethod
    def delete_ticket(ticket_id_str: str) -> Dict[str, Any]:
        query = {}
        if ticket_id_str.isdigit():
            query["ticketId"] = int(ticket_id_str)
        else:
            query["_id"] = ticket_id_str

        res = tickets_col.delete_one(query)
        if getattr(res, "deleted_count", 0) == 0:
            raise HTTPException(status_code=404, detail="Ticket not found to delete")
        return {"success": True, "message": "Ticket deleted successfully"}

    @staticmethod
    def update_ticket(ticket_id_str: str, update_data: TicketUpdate) -> Dict[str, Any]:
        query = {}
        if ticket_id_str.isdigit():
            query["ticketId"] = int(ticket_id_str)
        else:
            query["_id"] = ticket_id_str

        ticket = tickets_col.find_one(query)
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        updates = {}
        fields = update_data.dict(exclude_unset=True)
        for k, v in fields.items():
            if v is not None:
                updates[k] = v

        if updates:
            tickets_col.update_one(query, {"$set": updates})

        updated = tickets_col.find_one(query)
        updated["_id"] = str(updated["_id"])
        return updated
