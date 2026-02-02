"""
DocExtract - Upload Router
API endpoints for file uploads
"""

import os
import uuid
import aiofiles
from datetime import datetime
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models.document import Document, DocumentStatus
from schemas import UploadResponse, BatchUploadResponse
from services.extraction_service import process_document_task
from config import settings

router = APIRouter()


def validate_file(file: UploadFile) -> bool:
    """Validate file type and size"""
    if not file.filename:
        return False
    
    extension = file.filename.rsplit('.', 1)[-1].lower()
    return extension in settings.ALLOWED_EXTENSIONS


@router.post("/", response_model=BatchUploadResponse)
async def upload_files(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload multiple files for processing
    
    - Accepts PDF, JPG, PNG files
    - Maximum 20 files per upload
    - Maximum 50MB per file
    """
    if len(files) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 files allowed per upload")
    
    results = []
    successful = 0
    failed = 0
    document_ids = []
    
    for file in files:
        try:
            # Validate file
            if not validate_file(file):
                results.append(UploadResponse(
                    id=0,
                    filename=file.filename or "unknown",
                    status="error",
                    message=f"Invalid file type. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
                ))
                failed += 1
                continue
            
            # Check file size
            file.file.seek(0, 2)
            file_size = file.file.tell()
            file.file.seek(0)
            
            if file_size > settings.MAX_FILE_SIZE:
                results.append(UploadResponse(
                    id=0,
                    filename=file.filename or "unknown",
                    status="error",
                    message=f"File too large. Maximum size: {settings.MAX_FILE_SIZE // (1024*1024)}MB"
                ))
                failed += 1
                continue
            
            # Generate unique filename
            original_filename = file.filename
            extension = original_filename.rsplit('.', 1)[-1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{extension}"
            file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            # Create database record
            document = Document(
                filename=unique_filename,
                original_filename=original_filename,
                file_path=file_path,
                file_type=extension,
                file_size=file_size,
                status=DocumentStatus.PENDING.value
            )
            
            db.add(document)
            await db.commit()
            await db.refresh(document)
            
            document_ids.append(document.id)
            
            results.append(UploadResponse(
                id=document.id,
                filename=original_filename,
                status="pending",
                message="File uploaded successfully, queued for processing"
            ))
            successful += 1
            
        except Exception as e:
            results.append(UploadResponse(
                id=0,
                filename=file.filename or "unknown",
                status="error",
                message=str(e)
            ))
            failed += 1
    
    # Start background processing for all uploaded documents
    for doc_id in document_ids:
        background_tasks.add_task(process_document_background, doc_id)
    
    return BatchUploadResponse(
        total=len(files),
        successful=successful,
        failed=failed,
        documents=results
    )


@router.post("/single", response_model=UploadResponse)
async def upload_single_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """Upload a single file for processing"""
    
    if not validate_file(file):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    
    # Check file size
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)
    
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    # Generate unique filename
    original_filename = file.filename
    extension = original_filename.rsplit('.', 1)[-1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Create database record
    document = Document(
        filename=unique_filename,
        original_filename=original_filename,
        file_path=file_path,
        file_type=extension,
        file_size=file_size,
        status=DocumentStatus.PENDING.value
    )
    
    db.add(document)
    await db.commit()
    await db.refresh(document)
    
    # Start background processing
    background_tasks.add_task(process_document_background, document.id)
    
    return UploadResponse(
        id=document.id,
        filename=original_filename,
        status="pending",
        message="File uploaded successfully, queued for processing"
    )


async def process_document_background(document_id: int):
    """Background task to process a document"""
    from database import AsyncSessionLocal
    
    async with AsyncSessionLocal() as db:
        try:
            await process_document_task(db, document_id)
        except Exception as e:
            # Update document with error
            result = await db.execute(
                select(Document).where(Document.id == document_id)
            )
            document = result.scalar_one_or_none()
            if document:
                document.status = DocumentStatus.ERROR.value
                document.error_message = str(e)
                await db.commit()
