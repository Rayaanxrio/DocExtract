"""
DocExtract - Documents Router
API endpoints for document management
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from database import get_db
from models.document import Document, DocumentStatus, DocumentType
from schemas import (
    DocumentResponse, 
    DocumentListResponse, 
    DocumentUpdate,
    ProcessingStatus,
    DashboardStats
)
from services.extraction_service import process_document_task

router = APIRouter()


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    document_type: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    List all documents with pagination and filtering
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **status**: Filter by status (pending, processing, complete, error, review_required)
    - **document_type**: Filter by type (invoice, contract, receipt, unknown)
    - **search**: Search in filename, vendor
    """
    # Build query
    query = select(Document)
    count_query = select(func.count(Document.id))
    
    # Apply filters
    if status:
        query = query.where(Document.status == status)
        count_query = count_query.where(Document.status == status)
    
    if document_type:
        query = query.where(Document.document_type == document_type.lower())
        count_query = count_query.where(Document.document_type == document_type.lower())
    
    if search:
        search_filter = or_(
            Document.original_filename.ilike(f"%{search}%"),
            Document.vendor.ilike(f"%{search}%")
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(Document.created_at.desc()).offset(offset).limit(page_size)
    
    # Execute query
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return DocumentListResponse(
        total=total,
        page=page,
        page_size=page_size,
        documents=[_document_to_response(doc) for doc in documents]
    )


@router.get("/stats", response_model=DashboardStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics"""
    
    # Total documents
    total_result = await db.execute(select(func.count(Document.id)))
    total = total_result.scalar()
    
    # By status
    status_query = select(Document.status, func.count(Document.id)).group_by(Document.status)
    status_result = await db.execute(status_query)
    status_counts = dict(status_result.fetchall())
    
    # By type
    type_query = select(Document.document_type, func.count(Document.id)).group_by(Document.document_type)
    type_result = await db.execute(type_query)
    type_counts = dict(type_result.fetchall())
    
    # Average confidence
    avg_query = select(func.avg(Document.confidence_score)).where(
        Document.status.in_([DocumentStatus.COMPLETE.value, DocumentStatus.REVIEW_REQUIRED.value])
    )
    avg_result = await db.execute(avg_query)
    avg_confidence = avg_result.scalar() or 0
    
    return DashboardStats(
        total_documents=total,
        processed=status_counts.get(DocumentStatus.COMPLETE.value, 0),
        pending=status_counts.get(DocumentStatus.PENDING.value, 0) + status_counts.get(DocumentStatus.PROCESSING.value, 0),
        errors=status_counts.get(DocumentStatus.ERROR.value, 0),
        review_required=status_counts.get(DocumentStatus.REVIEW_REQUIRED.value, 0),
        by_type=type_counts,
        avg_confidence=round(avg_confidence, 2)
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single document by ID"""
    
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return _document_to_response(document)


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: int,
    update: DocumentUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update document fields"""
    
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Update fields
    if update.document_type is not None:
        document.document_type = update.document_type.lower()
    
    if update.vendor is not None:
        document.vendor = update.vendor
    
    if update.document_date is not None:
        document.document_date = update.document_date
    
    if update.total_amount is not None:
        document.total_amount = update.total_amount
    
    if update.extracted_fields is not None:
        document.extracted_fields = update.extracted_fields
    
    if update.is_verified is not None:
        document.is_verified = 1 if update.is_verified else 0
        if update.is_verified:
            document.verified_at = datetime.utcnow()
            # If verified, mark as complete
            if document.status == DocumentStatus.REVIEW_REQUIRED.value:
                document.status = DocumentStatus.COMPLETE.value
    
    document.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(document)
    
    return _document_to_response(document)


@router.post("/{document_id}/verify", response_model=DocumentResponse)
async def verify_document(document_id: int, db: AsyncSession = Depends(get_db)):
    """Mark document as verified"""
    
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document.is_verified = 1
    document.verified_at = datetime.utcnow()
    document.status = DocumentStatus.COMPLETE.value
    document.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(document)
    
    return _document_to_response(document)


@router.post("/{document_id}/reprocess", response_model=ProcessingStatus)
async def reprocess_document(
    document_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Reprocess a document"""
    
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Reset document status
    document.status = DocumentStatus.PENDING.value
    document.error_message = None
    await db.commit()
    
    # Add to background tasks
    from routers.upload import process_document_background
    background_tasks.add_task(process_document_background, document_id)
    
    return ProcessingStatus(
        document_id=document_id,
        status="pending",
        progress=0,
        current_step="queued",
        message="Document queued for reprocessing"
    )


@router.delete("/{document_id}")
async def delete_document(document_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a document"""
    
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete file
    import os
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete from database
    await db.delete(document)
    await db.commit()
    
    return {"message": "Document deleted successfully"}


@router.delete("/")
async def delete_multiple_documents(
    document_ids: List[int] = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Delete multiple documents"""
    
    import os
    
    result = await db.execute(
        select(Document).where(Document.id.in_(document_ids))
    )
    documents = result.scalars().all()
    
    deleted = 0
    for document in documents:
        # Delete file
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
        
        await db.delete(document)
        deleted += 1
    
    await db.commit()
    
    return {"message": f"{deleted} documents deleted successfully"}


def _document_to_response(document: Document) -> DocumentResponse:
    """Convert Document model to response schema"""
    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        original_filename=document.original_filename,
        file_type=document.file_type,
        file_size=document.file_size,
        status=document.status,
        error_message=document.error_message,
        ocr_text=document.ocr_text,
        document_type=document.document_type,
        confidence_score=document.confidence_score or 0,
        extracted_fields=document.extracted_fields,
        vendor=document.vendor,
        document_date=document.document_date,
        total_amount=document.total_amount,
        is_verified=bool(document.is_verified),
        verified_at=document.verified_at,
        created_at=document.created_at,
        updated_at=document.updated_at,
        processed_at=document.processed_at
    )
