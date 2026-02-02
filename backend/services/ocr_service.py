"""
DocExtract - OCR Service
Tesseract-based OCR for image and PDF text extraction
"""

import os
import re
import asyncio
import sys
from typing import Optional, Tuple
from pathlib import Path
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
from config import settings
import logging

logger = logging.getLogger(__name__)


class OCRService:
    """Service for extracting text from images and PDFs using Tesseract"""
    
    def __init__(self):
        """Initialize OCR service"""
        self._configure_tesseract()
        self.language = settings.OCR_LANGUAGE
        self.pdf_dpi = settings.PDF_DPI
    
    def _configure_tesseract(self):
        """Configure Tesseract executable path"""
        tesseract_cmd = settings.TESSERACT_CMD
        
        # If a path is specified in settings, use it
        if tesseract_cmd and os.path.exists(tesseract_cmd):
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            logger.info(f"Using Tesseract at: {tesseract_cmd}")
            return
        
        # Try common Windows paths
        if sys.platform == 'win32':
            common_paths = [
                r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
                os.path.expanduser(r"~\AppData\Local\Tesseract-OCR\tesseract.exe"),
            ]
            
            for path in common_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    logger.info(f"Found Tesseract at: {path}")
                    return
        
        # Try to find tesseract in PATH
        try:
            # Test if tesseract is accessible
            pytesseract.get_tesseract_version()
            logger.info("Using Tesseract from system PATH")
        except Exception as e:
            error_msg = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                     TESSERACT OCR NOT FOUND!                                 ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ Tesseract OCR is required but was not found on your system.                  ║
║                                                                              ║
║ To fix this:                                                                 ║
║ 1. Install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki    ║
║ 2. After installation, find the path to tesseract.exe                        ║
║ 3. Update your .env file with:                                               ║
║    TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe              ║
║                                                                              ║
║ Common installation paths on Windows:                                        ║
║ - C:\\Program Files\\Tesseract-OCR\\tesseract.exe                             ║
║ - C:\\Program Files (x86)\\Tesseract-OCR\\tesseract.exe                       ║
║                                                                              ║
║ Run 'where.exe tesseract' in PowerShell to find it if installed.            ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
            logger.error(error_msg)
            raise RuntimeError(f"Tesseract not found. {str(e)}")
    
    async def process_file(self, file_path: str) -> Tuple[str, float]:
        """
        Process a file and extract text using OCR
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = file_path.suffix.lower()
        
        if extension in ['.jpg', '.jpeg', '.png', '.tiff', '.bmp']:
            return await self._process_image(str(file_path))
        elif extension == '.pdf':
            return await self._process_pdf(str(file_path))
        else:
            raise ValueError(f"Unsupported file type: {extension}")
    
    async def _process_image(self, image_path: str) -> Tuple[str, float]:
        """
        Process a single image file
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._ocr_image, image_path)
    
    def _ocr_image(self, image_path: str) -> Tuple[str, float]:
        """
        Perform OCR on an image (sync function for executor)
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        try:
            image = Image.open(image_path)
            
            # Preprocess image for better OCR
            image = self._preprocess_image(image)
            
            # Get OCR data with confidence
            ocr_data = pytesseract.image_to_data(
                image, 
                lang=self.language,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text
            text = pytesseract.image_to_string(image, lang=self.language)
            
            # Calculate average confidence
            confidences = [int(conf) for conf in ocr_data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            # Clean the extracted text
            clean_text = self._clean_text(text)
            
            return clean_text, avg_confidence
            
        except Exception as e:
            logger.error(f"Error processing image {image_path}: {str(e)}")
            raise
    
    async def _process_pdf(self, pdf_path: str) -> Tuple[str, float]:
        """
        Process a PDF file by converting pages to images
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._ocr_pdf, pdf_path)
    
    def _ocr_pdf(self, pdf_path: str) -> Tuple[str, float]:
        """
        Perform OCR on a PDF (sync function for executor)
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        try:
            # Convert PDF pages to images
            images = convert_from_path(pdf_path, dpi=self.pdf_dpi)
            
            all_text = []
            all_confidences = []
            
            for i, image in enumerate(images):
                logger.info(f"Processing PDF page {i + 1}/{len(images)}")
                
                # Preprocess image
                image = self._preprocess_image(image)
                
                # Get OCR data with confidence
                ocr_data = pytesseract.image_to_data(
                    image,
                    lang=self.language,
                    output_type=pytesseract.Output.DICT
                )
                
                # Extract text
                text = pytesseract.image_to_string(image, lang=self.language)
                all_text.append(text)
                
                # Collect confidences
                confidences = [int(conf) for conf in ocr_data['conf'] if int(conf) > 0]
                all_confidences.extend(confidences)
            
            # Merge all pages
            merged_text = "\n\n--- Page Break ---\n\n".join(all_text)
            
            # Calculate overall confidence
            avg_confidence = sum(all_confidences) / len(all_confidences) if all_confidences else 0.0
            
            # Clean the text
            clean_text = self._clean_text(merged_text)
            
            return clean_text, avg_confidence
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
            raise
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR results
        
        Args:
            image: PIL Image object
            
        Returns:
            Preprocessed PIL Image
        """
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert to grayscale for better OCR
        image = image.convert('L')
        
        # Resize if image is too small
        width, height = image.size
        if width < 1000:
            ratio = 1000 / width
            new_size = (int(width * ratio), int(height * ratio))
            image = image.resize(new_size, Image.Resampling.LANCZOS)
        
        return image
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text
        
        Args:
            text: Raw OCR text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove leading/trailing whitespace from lines
        lines = [line.strip() for line in text.split('\n')]
        
        # Remove empty lines
        lines = [line for line in lines if line]
        
        # Rejoin with single newlines
        text = '\n'.join(lines)
        
        # Fix common OCR errors
        text = self._fix_common_errors(text)
        
        return text.strip()
    
    def _fix_common_errors(self, text: str) -> str:
        """
        Fix common OCR errors
        
        Args:
            text: Text with potential errors
            
        Returns:
            Text with common errors fixed
        """
        # Common OCR substitutions
        replacements = {
            '|': 'I',  # Pipe often misread as I
            '0': 'O',  # Context-dependent, be careful
            '1': 'l',  # Context-dependent, be careful
        }
        
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.,;:!?])', r'\1', text)
        
        # Fix multiple spaces
        text = re.sub(r' +', ' ', text)
        
        # Fix common date patterns
        text = re.sub(r'(\d{1,2})\s*/\s*(\d{1,2})\s*/\s*(\d{2,4})', r'\1/\2/\3', text)
        
        # Fix currency patterns
        text = re.sub(r'\$\s+(\d)', r'$\1', text)
        
        return text


# Singleton instance
ocr_service = OCRService()


async def process_ocr(file_path: str) -> Tuple[str, float]:
    """
    Main function to process OCR on a file
    
    Args:
        file_path: Path to the file to process
        
    Returns:
        Tuple of (clean_text, confidence_score)
    """
    return await ocr_service.process_file(file_path)
