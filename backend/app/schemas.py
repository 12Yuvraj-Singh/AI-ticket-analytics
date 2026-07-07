from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Attachment schemas
class AttachmentBase(BaseModel):
    type: str
    path: str
    ocr_text: Optional[str] = None

class AttachmentCreate(AttachmentBase):
    pass

class AttachmentResponse(AttachmentBase):
    attachment_id: int
    ticket_id: int

    class Config:
        orm_mode = True
        from_attributes = True

# Prediction schemas
class PredictionBase(BaseModel):
    category: str
    subcategory: str
    confidence: float
    severity: str
    priority: str
    original_text: Optional[str] = None
    normalized_text: Optional[str] = None
    language: Optional[str] = "English"

class PredictionCreate(PredictionBase):
    pass

class PredictionResponse(PredictionBase):
    prediction_id: int
    ticket_id: int

    class Config:
        orm_mode = True
        from_attributes = True

# Resolution schemas
class ResolutionBase(BaseModel):
    kb_article: Optional[str] = None
    llm_answer: Optional[str] = None
    engineer_answer: Optional[str] = None

class ResolutionCreate(ResolutionBase):
    pass

class ResolutionResponse(ResolutionBase):
    resolution_id: int
    ticket_id: int

    class Config:
        orm_mode = True
        from_attributes = True

# Feedback schemas
class FeedbackBase(BaseModel):
    accepted: bool
    rating: int
    comments: Optional[str] = None

class FeedbackCreate(FeedbackBase):
    pass

class FeedbackResponse(FeedbackBase):
    feedback_id: int
    ticket_id: int

    class Config:
        orm_mode = True
        from_attributes = True

# Ticket schemas
class TicketCreate(BaseModel):
    company: str
    user: str
    title: str
    description: str
    priority: Optional[str] = None # Will be classified if not provided

class TicketResponse(BaseModel):
    ticket_id: int
    company: str
    user: str
    title: str
    description: str
    priority: str
    status: str
    created_at: datetime
    updated_at: datetime
    attachments: List[AttachmentResponse] = []
    prediction: Optional[PredictionResponse] = None
    resolution: Optional[ResolutionResponse] = None
    feedback: Optional[FeedbackResponse] = None

    class Config:
        orm_mode = True
        from_attributes = True

# Dashboard Stats Response
class DashboardStats(BaseModel):
    total_tickets: int
    auto_resolved_count: int
    escalated_count: int
    open_count: int
    auto_resolution_rate: float
    escalation_rate: float
    accuracy_rate: float
    avg_latency: float
    category_distribution: dict
