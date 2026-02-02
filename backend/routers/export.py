"""
DocExtract - Export Router
API endpoints for data export (CSV, JSON)
"""

import csv
import json
import io
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models.document import Document, DocumentStatus
from schemas import ExportRequest

router = APIRouter()


@router.get("/json")
async def export_json(
    document_ids: Optional[List[int]] = Query(None),
    document_type: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Export documents as JSON
    
    - **document_ids**: Specific document IDs to export
    - **document_type**: Filter by document type
    - **status**: Filter by status
    """
    documents = await _get_documents_for_export(db, document_ids, document_type, status)
    
    export_data = {
        "export_date": datetime.utcnow().isoformat(),
        "total_documents": len(documents),
        "documents": [_document_to_export_dict(doc) for doc in documents]
    }
    
    # Create filename
    filename = f"docextract_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    
    return JSONResponse(
        content=export_data,
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.get("/csv")
async def export_csv(
    document_ids: Optional[List[int]] = Query(None),
    document_type: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Export documents as CSV
    
    - **document_ids**: Specific document IDs to export
    - **document_type**: Filter by document type
    - **status**: Filter by status
    """
    documents = await _get_documents_for_export(db, document_ids, document_type, status)
    
    # Create CSV in memory
    output = io.StringIO()
    
    # Define CSV fields
    fieldnames = [
        "id",
        "filename",
        "document_type",
        "status",
        "confidence_score",
        "vendor",
        "document_date",
        "total_amount",
        "invoice_number",
        "parties",
        "contract_value",
        "is_verified",
        "created_at",
        "processed_at"
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    
    for doc in documents:
        row = _document_to_csv_row(doc)
        writer.writerow(row)
    
    # Seek to beginning
    output.seek(0)
    
    # Create filename
    filename = f"docextract_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.post("/")
async def export_documents(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Export documents with custom options
    
    Request body:
    - **format**: "json" or "csv"
    - **document_ids**: Optional list of specific document IDs
    - **document_type**: Optional filter by document type
    - **status**: Optional filter by status
    """
    documents = await _get_documents_for_export(
        db, 
        request.document_ids, 
        request.document_type, 
        request.status
    )
    
    if request.format == "json":
        export_data = {
            "export_date": datetime.utcnow().isoformat(),
            "total_documents": len(documents),
            "documents": [_document_to_export_dict(doc) for doc in documents]
        }
        
        filename = f"docextract_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        
        return JSONResponse(
            content=export_data,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    
    elif request.format == "csv":
        output = io.StringIO()
        
        fieldnames = [
            "id", "filename", "document_type", "status", "confidence_score",
            "vendor", "document_date", "total_amount", "invoice_number",
            "parties", "contract_value", "is_verified", "created_at", "processed_at"
        ]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for doc in documents:
            writer.writerow(_document_to_csv_row(doc))
        
        output.seek(0)
        filename = f"docextract_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return StreamingResponse(
            io.BytesIO(output.getvalue().encode('utf-8')),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    
    else:
        raise HTTPException(status_code=400, detail="Invalid export format")


async def _get_documents_for_export(
    db: AsyncSession,
    document_ids: Optional[List[int]] = None,
    document_type: Optional[str] = None,
    status: Optional[str] = None
) -> List[Document]:
    """Get documents matching export criteria"""
    
    query = select(Document)
    
    if document_ids:
        query = query.where(Document.id.in_(document_ids))
    
    if document_type:
        query = query.where(Document.document_type == document_type.lower())
    
    if status:
        query = query.where(Document.status == status)
    
    query = query.order_by(Document.created_at.desc())
    
    result = await db.execute(query)
    return result.scalars().all()


def _document_to_export_dict(document: Document) -> dict:
    """Convert document to export dictionary"""
    fields = document.extracted_fields or {}
    
    return {
        "id": document.id,
        "filename": document.original_filename,
        "document_type": document.document_type,
        "status": document.status,
        "confidence_score": document.confidence_score,
        "vendor": document.vendor,
        "document_date": document.document_date.isoformat() if document.document_date else None,
        "total_amount": document.total_amount,
        "extracted_fields": fields,
        "is_verified": bool(document.is_verified),
        "created_at": document.created_at.isoformat() if document.created_at else None,
        "processed_at": document.processed_at.isoformat() if document.processed_at else None
    }


def _document_to_csv_row(document: Document) -> dict:
    """Convert document to CSV row"""
    fields = document.extracted_fields or {}
    
    return {
        "id": document.id,
        "filename": document.original_filename,
        "document_type": document.document_type,
        "status": document.status,
        "confidence_score": document.confidence_score,
        "vendor": document.vendor,
        "document_date": document.document_date.isoformat() if document.document_date else "",
        "total_amount": document.total_amount or "",
        "invoice_number": fields.get("invoice_number", ""),
        "parties": ", ".join(fields.get("parties", [])) if isinstance(fields.get("parties"), list) else fields.get("parties", ""),
        "contract_value": fields.get("contract_value", ""),
        "is_verified": "Yes" if document.is_verified else "No",
        "created_at": document.created_at.isoformat() if document.created_at else "",
        "processed_at": document.processed_at.isoformat() if document.processed_at else ""
    }
