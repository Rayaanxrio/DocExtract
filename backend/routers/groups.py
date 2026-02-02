"""
DocExtract - Groups Router
API endpoints for document grouping
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from collections import defaultdict

from database import get_db
from models.document import Document, DocumentStatus
from schemas import GroupedResponse, GroupItem, DocumentResponse

router = APIRouter()


@router.get("/", response_model=GroupedResponse)
async def get_grouped_documents(
    group_by: str = Query("document_type", regex="^(document_type|vendor|date)$"),
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get documents grouped by a field
    
    - **group_by**: Field to group by (document_type, vendor, date)
    - **status**: Filter by status before grouping
    """
    
    # Build query
    query = select(Document)
    
    if status:
        query = query.where(Document.status == status)
    
    # Execute query
    result = await db.execute(query.order_by(Document.created_at.desc()))
    documents = result.scalars().all()
    
    # Group documents
    groups = defaultdict(list)
    
    for doc in documents:
        if group_by == "document_type":
            key = doc.document_type or "unknown"
        elif group_by == "vendor":
            key = doc.vendor or "Unknown Vendor"
        elif group_by == "date":
            if doc.document_date:
                key = doc.document_date.strftime("%Y-%m")
            else:
                key = "No Date"
        else:
            key = "other"
        
        groups[key].append(_document_to_response(doc))
    
    # Convert to response format
    group_items = [
        GroupItem(
            group_key=key,
            count=len(docs),
            documents=docs
        )
        for key, docs in sorted(groups.items())
    ]
    
    return GroupedResponse(
        group_by=group_by,
        total_groups=len(group_items),
        groups=group_items
    )


@router.get("/summary")
async def get_group_summary(
    group_by: str = Query("document_type", regex="^(document_type|vendor|date)$"),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get summary counts for groups without full document data
    """
    
    if group_by == "document_type":
        query = select(
            Document.document_type,
            func.count(Document.id)
        ).group_by(Document.document_type)
    elif group_by == "vendor":
        query = select(
            Document.vendor,
            func.count(Document.id)
        ).group_by(Document.vendor)
    elif group_by == "date":
        # For SQLite, we need to format the date differently
        query = select(
            func.strftime("%Y-%m", Document.document_date).label("month"),
            func.count(Document.id)
        ).group_by("month")
    else:
        raise HTTPException(status_code=400, detail="Invalid group_by field")
    
    result = await db.execute(query)
    groups = result.fetchall()
    
    # Format response
    summary = []
    for group_key, count in groups:
        summary.append({
            "group_key": group_key or "Unknown",
            "count": count
        })
    
    # Sort by count descending
    summary.sort(key=lambda x: x["count"], reverse=True)
    
    return {
        "group_by": group_by,
        "total_groups": len(summary),
        "groups": summary
    }


@router.get("/by-type/{document_type}")
async def get_documents_by_type(
    document_type: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get all documents of a specific type"""
    
    # Count query
    count_query = select(func.count(Document.id)).where(
        Document.document_type == document_type.lower()
    )
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Documents query
    offset = (page - 1) * page_size
    query = select(Document).where(
        Document.document_type == document_type.lower()
    ).order_by(Document.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return {
        "document_type": document_type,
        "total": total,
        "page": page,
        "page_size": page_size,
        "documents": [_document_to_response(doc) for doc in documents]
    }


@router.get("/by-vendor/{vendor}")
async def get_documents_by_vendor(
    vendor: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """Get all documents from a specific vendor"""
    
    # Count query
    count_query = select(func.count(Document.id)).where(
        Document.vendor.ilike(f"%{vendor}%")
    )
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Documents query
    offset = (page - 1) * page_size
    query = select(Document).where(
        Document.vendor.ilike(f"%{vendor}%")
    ).order_by(Document.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    documents = result.scalars().all()
    
    return {
        "vendor": vendor,
        "total": total,
        "page": page,
        "page_size": page_size,
        "documents": [_document_to_response(doc) for doc in documents]
    }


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
