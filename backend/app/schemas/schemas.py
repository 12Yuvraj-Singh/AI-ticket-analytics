from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# Ticket Schemas
class TicketCreate(BaseModel):
    company: str
    email: str
    title: str
    description: str
    attachment_filename: Optional[str] = None
    attachment_data: Optional[str] = None # base64

class TicketUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    category: Optional[str] = None
    solution: Optional[str] = None

class TicketResponse(BaseModel):
    id: str = Field(alias="_id")
    ticketId: int
    company: str
    email: str
    title: str
    description: str
    category: str
    priority: str
    confidence: float
    status: str
    solution: str
    createdAt: str
    originalText: Optional[str] = None
    normalizedText: Optional[str] = None
    language: Optional[str] = "English"
    error_code: Optional[str] = None
    device: Optional[str] = "Unknown"
    operating_system: Optional[str] = "Unknown"
    application: Optional[str] = "Unknown"
    kb_article_id: Optional[str] = None

    class Config:
        populate_by_name = True

# AI Schemas
class ClassifyRequest(BaseModel):
    title: str
    description: str

class ClassifyResponse(BaseModel):
    category: str
    priority: str
    confidence: float
    department: str

class OCRRequest(BaseModel):
    image_data: str # base64 or filename

class OCRResponse(BaseModel):
    text: str

class ResolveRequest(BaseModel):
    title: str
    description: str
    category: str

class ResolveResponse(BaseModel):
    solution: str
    kb: str
    confidence: float

class CleanRequest(BaseModel):
    text: str

class CleanResponse(BaseModel):
    text: str

# Analytics Schema
class DashboardAnalytics(BaseModel):
    todayTickets: int
    monthlyTickets: int
    resolved: float # percentage
    escalated: float # percentage
    accuracy: float # percentage
    responseTime: float # seconds average
    resolvedCount: int
    escalatedCount: int
    category_distribution: Dict[str, int]
