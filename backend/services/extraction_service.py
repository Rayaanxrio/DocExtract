"""
DocExtract - Extraction Service
Full document processing pipeline
"""

import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.document import Document, ProcessingLog, DocumentStatus
from services.ocr_service import process_ocr
from services.llm_service import analyze_document
from config import settings
import logging
import time

logger = logging.getLogger(__name__)


class ExtractionService:
    """Service for processing documents through the full extraction pipeline"""
    
    def __init__(self, db: AsyncSession):
        """Initialize extraction service with database session"""
        self.db = db
    
    async def process_document(self, document_id: int) -> Dict[str, Any]:
        """
        Process a single document through the full pipeline
        
        Args:
            document_id: ID of the document to process
            
        Returns:
            Processing result dictionary
        """
        start_time = time.time()
        
        # Get document
        result = await self.db.execute(
            select(Document).where(Document.id == document_id)
        )
        document = result.scalar_one_or_none()
        
        if not document:
            raise ValueError(f"Document not found: {document_id}")
        
        try:
            # Update status to processing
            document.status = DocumentStatus.PROCESSING.value
            await self.db.commit()
            
            # Step 1: OCR
            logger.info(f"Starting OCR for document {document_id}")
            ocr_start = time.time()
            
            try:
                ocr_text, ocr_confidence = await process_ocr(document.file_path)
                
                document.ocr_text = ocr_text
                document.ocr_confidence = ocr_confidence
                
                await self._log_step(
                    document_id, "ocr", "success",
                    f"Extracted {len(ocr_text)} characters",
                    int((time.time() - ocr_start) * 1000)
                )
                
            except Exception as e:
                await self._log_step(document_id, "ocr", "error", str(e))
                raise Exception(f"OCR failed: {str(e)}")
            
            # Step 2: LLM Analysis
            logger.info(f"Starting LLM analysis for document {document_id}")
            llm_start = time.time()
            
            try:
                llm_result = await analyze_document(ocr_text)
                
                await self._log_step(
                    document_id, "llm", "success",
                    f"Type: {llm_result.get('document_type')}, Confidence: {llm_result.get('confidence')}",
                    int((time.time() - llm_start) * 1000)
                )
                
            except Exception as e:
                await self._log_step(document_id, "llm", "error", str(e))
                raise Exception(f"LLM analysis failed: {str(e)}")
            
            # Step 3: Update document with results
            document.document_type = llm_result.get("document_type", "unknown").lower()
            document.confidence_score = llm_result.get("confidence", 0)
            document.extracted_fields = llm_result.get("fields", {})
            
            # Extract common fields
            fields = llm_result.get("fields", {})
            document.vendor = fields.get("vendor") or fields.get("parties", [None])[0] if isinstance(fields.get("parties"), list) else fields.get("parties")
            
            # Parse date if present
            date_str = fields.get("date") or fields.get("effective_date")
            if date_str:
                document.document_date = self._parse_date(date_str)
            
            # Parse amount if present
            amount_str = fields.get("total_amount") or fields.get("contract_value")
            if amount_str:
                document.total_amount = self._parse_amount(amount_str)
            
            # Determine final status
            if document.confidence_score < settings.CONFIDENCE_THRESHOLD:
                document.status = DocumentStatus.REVIEW_REQUIRED.value
            else:
                document.status = DocumentStatus.COMPLETE.value
            
            document.processed_at = datetime.utcnow()
            
            await self.db.commit()
            
            total_time = int((time.time() - start_time) * 1000)
            await self._log_step(
                document_id, "complete", "success",
                f"Total processing time: {total_time}ms",
                total_time
            )
            
            logger.info(f"Document {document_id} processed successfully")
            
            return {
                "document_id": document_id,
                "success": True,
                "document_type": document.document_type,
                "confidence": document.confidence_score,
                "extracted_fields": document.extracted_fields
            }
            
        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            
            document.status = DocumentStatus.ERROR.value
            document.error_message = str(e)
            await self.db.commit()
            
            return {
                "document_id": document_id,
                "success": False,
                "error": str(e)
            }
    
    async def process_batch(self, document_ids: list) -> list:
        """
        Process multiple documents in batch
        
        Args:
            document_ids: List of document IDs to process
            
        Returns:
            List of processing results
        """
        results = []
        
        # Process in batches
        batch_size = settings.BATCH_SIZE
        for i in range(0, len(document_ids), batch_size):
            batch = document_ids[i:i + batch_size]
            
            # Process batch concurrently
            tasks = [self.process_document(doc_id) for doc_id in batch]
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for doc_id, result in zip(batch, batch_results):
                if isinstance(result, Exception):
                    results.append({
                        "document_id": doc_id,
                        "success": False,
                        "error": str(result)
                    })
                else:
                    results.append(result)
        
        return results
    
    async def _log_step(
        self, 
        document_id: int, 
        step: str, 
        status: str, 
        message: str = None,
        duration_ms: int = None
    ):
        """Log a processing step"""
        log = ProcessingLog(
            document_id=document_id,
            step=step,
            status=status,
            message=message,
            duration_ms=duration_ms
        )
        self.db.add(log)
        await self.db.commit()
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime"""
        if not date_str:
            return None
        
        date_formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%B %d, %Y",
            "%b %d, %Y",
            "%Y/%m/%d",
            "%d-%m-%Y",
            "%m-%d-%Y"
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        
        return None
    
    def _parse_amount(self, amount_str: str) -> Optional[float]:
        """Parse amount string to float"""
        if not amount_str:
            return None
        
        try:
            # Remove currency symbols and whitespace
            cleaned = str(amount_str).replace("$", "").replace(",", "").replace(" ", "").strip()
            return float(cleaned)
        except ValueError:
            return None


async def process_document_task(db: AsyncSession, document_id: int) -> Dict[str, Any]:
    """
    Background task to process a document
    
    Args:
        db: Database session
        document_id: Document ID to process
        
    Returns:
        Processing result
    """
    service = ExtractionService(db)
    return await service.process_document(document_id)


async def process_batch_task(db: AsyncSession, document_ids: list) -> list:
    """
    Background task to process multiple documents
    
    Args:
        db: Database session
        document_ids: List of document IDs to process
        
    Returns:
        List of processing results
    """
    service = ExtractionService(db)
    return await service.process_batch(document_ids)
