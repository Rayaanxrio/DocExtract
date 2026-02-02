"""
DocExtract - Pydantic Schemas
Request/Response models for API validation
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class DocumentStatusEnum(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETE = "complete"
    ERROR = "error"
    REVIEW_REQUIRED = "review_required"


class DocumentTypeEnum(str, Enum):
    INVOICE = "invoice"
    CONTRACT = "contract"
    RECEIPT = "receipt"
    UNKNOWN = "unknown"


# ============== Document Schemas ==============

class DocumentBase(BaseModel):
    """Base document schema"""
    original_filename: str
    file_type: str


class DocumentCreate(DocumentBase):
    """Schema for creating a document"""
    filename: str
    file_path: str
    file_size: int


class DocumentUpdate(BaseModel):
    """Schema for updating document fields"""
    document_type: Optional[str] = None
    vendor: Optional[str] = None
    document_date: Optional[datetime] = None
    total_amount: Optional[float] = None
    extracted_fields: Optional[Dict[str, Any]] = None
    is_verified: Optional[bool] = None


class ExtractedFields(BaseModel):
    """Schema for extracted document fields"""
    invoice_number: Optional[str] = None
    vendor: Optional[str] = None
    date: Optional[str] = None
    total_amount: Optional[str] = None
    due_date: Optional[str] = None
    parties: Optional[List[str]] = None
    contract_value: Optional[str] = None
    effective_date: Optional[str] = None
    items: Optional[List[Dict[str, Any]]] = None
    tax_amount: Optional[str] = None
    subtotal: Optional[str] = None


class LLMResponse(BaseModel):
    """Schema for LLM extraction response"""
    document_type: str = Field(default="unknown")
    confidence: float = Field(default=0.0, ge=0, le=100)
    fields: Dict[str, Any] = Field(default_factory=dict)


class DocumentResponse(BaseModel):
    """Schema for document API response"""
    id: int
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    status: str
    error_message: Optional[str] = None
    ocr_text: Optional[str] = None
    document_type: str
    confidence_score: float
    extracted_fields: Optional[Dict[str, Any]] = None
    vendor: Optional[str] = None
    document_date: Optional[datetime] = None
    total_amount: Optional[float] = None
    is_verified: bool
    verified_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Schema for paginated document list"""
    total: int
    page: int
    page_size: int
    documents: List[DocumentResponse]


# ============== Upload Schemas ==============

class UploadResponse(BaseModel):
    """Schema for file upload response"""
    id: int
    filename: str
    status: str
    message: str


class BatchUploadResponse(BaseModel):
    """Schema for batch upload response"""
    total: int
    successful: int
    failed: int
    documents: List[UploadResponse]


# ============== Group Schemas ==============

class GroupItem(BaseModel):
    """Schema for a group with documents"""
    group_key: str
    count: int
    documents: List[DocumentResponse]


class GroupedResponse(BaseModel):
    """Schema for grouped documents response"""
    group_by: str
    total_groups: int
    groups: List[GroupItem]


# ============== Export Schemas ==============

class ExportRequest(BaseModel):
    """Schema for export request"""
    format: str = Field(default="json", pattern="^(json|csv)$")
    document_ids: Optional[List[int]] = None
    document_type: Optional[str] = None
    status: Optional[str] = None


class ExportResponse(BaseModel):
    """Schema for export response"""
    format: str
    total_documents: int
    filename: str


# ============== Processing Schemas ==============

class ProcessingStatus(BaseModel):
    """Schema for processing status"""
    document_id: int
    status: str
    progress: int = Field(ge=0, le=100)
    current_step: str
    message: Optional[str] = None


class ProcessingResult(BaseModel):
    """Schema for processing result"""
    document_id: int
    success: bool
    document_type: Optional[str] = None
    confidence: Optional[float] = None
    extracted_fields: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


# ============== Statistics Schemas ==============

class DashboardStats(BaseModel):
    """Schema for dashboard statistics"""
    total_documents: int
    processed: int
    pending: int
    errors: int
    review_required: int
    by_type: Dict[str, int]
    avg_confidence: float
