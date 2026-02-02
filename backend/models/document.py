"""
DocExtract - Database Models
SQLAlchemy ORM models for documents and extracted data
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum
from datetime import datetime


class DocumentStatus(str, enum.Enum):
    """Document processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETE = "complete"
    ERROR = "error"
    REVIEW_REQUIRED = "review_required"


class DocumentType(str, enum.Enum):
    """Document classification types"""
    INVOICE = "invoice"
    CONTRACT = "contract"
    RECEIPT = "receipt"
    UNKNOWN = "unknown"


class Document(Base):
    """Main document model"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # File information
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(10), nullable=False)  # pdf, jpg, png
    file_size = Column(Integer, nullable=False)
    
    # Processing status
    status = Column(String(20), default=DocumentStatus.PENDING.value)
    error_message = Column(Text, nullable=True)
    
    # OCR results
    ocr_text = Column(Text, nullable=True)
    ocr_confidence = Column(Float, nullable=True)
    
    # LLM extraction results
    document_type = Column(String(20), default=DocumentType.UNKNOWN.value)
    confidence_score = Column(Float, default=0.0)
    extracted_fields = Column(JSON, nullable=True)
    
    # Common extracted fields (denormalized for easy querying)
    vendor = Column(String(255), nullable=True)
    document_date = Column(DateTime, nullable=True)
    total_amount = Column(Float, nullable=True)
    
    # Verification
    is_verified = Column(Integer, default=0)  # 0 = False, 1 = True
    verified_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    processed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Document {self.id}: {self.original_filename}>"
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "filename": self.filename,
            "original_filename": self.original_filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "status": self.status,
            "error_message": self.error_message,
            "ocr_text": self.ocr_text,
            "document_type": self.document_type,
            "confidence_score": self.confidence_score,
            "extracted_fields": self.extracted_fields,
            "vendor": self.vendor,
            "document_date": self.document_date.isoformat() if self.document_date else None,
            "total_amount": self.total_amount,
            "is_verified": bool(self.is_verified),
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None
        }


class ProcessingLog(Base):
    """Processing log for tracking document processing history"""
    __tablename__ = "processing_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    
    step = Column(String(50), nullable=False)  # ocr, llm, parse, save
    status = Column(String(20), nullable=False)  # success, error
    message = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=func.now())
    
    def __repr__(self):
        return f"<ProcessingLog {self.id}: {self.step} - {self.status}>"
