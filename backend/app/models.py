import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from .database import Base

class Ticket(Base):
    __tablename__ = "tickets"

    ticket_id = Column(Integer, primary_key=True, index=True)
    company = Column(String, index=True)
    user = Column(String)
    title = Column(String)
    description = Column(Text)
    priority = Column(String)  # Low, Medium, High, Critical
    status = Column(String, default="Open")  # Open, Resolved, Escalated
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    attachments = relationship("Attachment", back_populates="ticket", cascade="all, delete-orphan")
    prediction = relationship("Prediction", back_populates="ticket", uselist=False, cascade="all, delete-orphan")
    resolution = relationship("Resolution", back_populates="ticket", uselist=False, cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="ticket", uselist=False, cascade="all, delete-orphan")


class Attachment(Base):
    __tablename__ = "attachments"

    attachment_id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.ticket_id"), nullable=False)
    type = Column(String)  # Image, Log, PDF, etc.
    path = Column(String)
    ocr_text = Column(Text, nullable=True)

    ticket = relationship("Ticket", back_populates="attachments")


class Prediction(Base):
    __tablename__ = "predictions"

    prediction_id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.ticket_id"), nullable=False, unique=True)
    category = Column(String)
    subcategory = Column(String)
    confidence = Column(Float)
    severity = Column(String)
    priority = Column(String)
    original_text = Column(Text, nullable=True)
    normalized_text = Column(Text, nullable=True)
    language = Column(String, default="English")

    ticket = relationship("Ticket", back_populates="prediction")


class Resolution(Base):
    __tablename__ = "resolutions"

    resolution_id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.ticket_id"), nullable=False, unique=True)
    kb_article = Column(Text, nullable=True)
    llm_answer = Column(Text, nullable=True)
    engineer_answer = Column(Text, nullable=True)

    ticket = relationship("Ticket", back_populates="resolution")


class Feedback(Base):
    __tablename__ = "feedbacks"

    feedback_id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.ticket_id"), nullable=False, unique=True)
    accepted = Column(Boolean)
    rating = Column(Integer)  # 1 to 5
    comments = Column(Text, nullable=True)

    ticket = relationship("Ticket", back_populates="feedback")
