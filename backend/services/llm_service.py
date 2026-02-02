"""
DocExtract - LLM Service
Local LLM integration for document analysis (Ollama or HuggingFace)
"""

import json
import re
import asyncio
import httpx
from typing import Dict, Any, Optional
from config import settings
import logging

logger = logging.getLogger(__name__)


class LLMService:
    """Service for analyzing documents using local LLM"""
    
    def __init__(self):
        """Initialize LLM service"""
        self.provider = settings.LLM_PROVIDER
        self.timeout = settings.LLM_TIMEOUT
        self.max_tokens = settings.LLM_MAX_TOKENS
        
        # Ollama settings
        self.ollama_url = f"{settings.OLLAMA_BASE_URL}/api/generate"
        self.ollama_model = settings.OLLAMA_MODEL
        
        # HuggingFace model (lazy loaded)
        self._hf_model = None
        self._hf_tokenizer = None
    
    async def analyze_document(self, text: str) -> Dict[str, Any]:
        """
        Analyze document text and extract structured information
        
        Args:
            text: OCR extracted text
            
        Returns:
            Structured JSON with document type and extracted fields
        """
        if not text or not text.strip():
            return self._get_empty_response()
        
        # Truncate text if too long
        max_chars = 4000
        if len(text) > max_chars:
            text = text[:max_chars] + "..."
        
        try:
            if self.provider == "ollama":
                return await self._analyze_with_ollama(text)
            elif self.provider == "huggingface":
                return await self._analyze_with_huggingface(text)
            else:
                raise ValueError(f"Unknown LLM provider: {self.provider}")
        except Exception as e:
            logger.error(f"LLM analysis failed: {str(e)}")
            return self._get_fallback_response(text, str(e))
    
    async def _analyze_with_ollama(self, text: str) -> Dict[str, Any]:
        """
        Analyze document using Ollama
        
        Args:
            text: Document text
            
        Returns:
            Structured extraction result
        """
        prompt = self._build_prompt(text)
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    self.ollama_url,
                    json={
                        "model": self.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "num_predict": self.max_tokens,
                            "temperature": 0.1
                        }
                    }
                )
                response.raise_for_status()
                
                result = response.json()
                llm_output = result.get("response", "")
                
                return self._parse_llm_response(llm_output)
                
            except httpx.TimeoutException:
                logger.error("Ollama request timed out")
                return self._get_fallback_response(text, "LLM timeout")
            except httpx.HTTPStatusError as e:
                logger.error(f"Ollama HTTP error: {e}")
                return self._get_fallback_response(text, f"HTTP error: {e.response.status_code}")
            except Exception as e:
                logger.error(f"Ollama error: {e}")
                return self._get_fallback_response(text, str(e))
    
    async def _analyze_with_huggingface(self, text: str) -> Dict[str, Any]:
        """
        Analyze document using HuggingFace Transformers
        
        Args:
            text: Document text
            
        Returns:
            Structured extraction result
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._hf_inference, text)
    
    def _hf_inference(self, text: str) -> Dict[str, Any]:
        """
        Perform inference using HuggingFace model (sync)
        
        Args:
            text: Document text
            
        Returns:
            Structured extraction result
        """
        try:
            # Lazy load model
            if self._hf_model is None:
                self._load_huggingface_model()
            
            prompt = self._build_prompt(text)
            
            inputs = self._hf_tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
            
            if hasattr(self._hf_model, 'device'):
                inputs = {k: v.to(self._hf_model.device) for k, v in inputs.items()}
            
            outputs = self._hf_model.generate(
                **inputs,
                max_new_tokens=self.max_tokens,
                temperature=0.1,
                do_sample=True,
                pad_token_id=self._hf_tokenizer.eos_token_id
            )
            
            response = self._hf_tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the generated part
            if prompt in response:
                response = response.replace(prompt, "").strip()
            
            return self._parse_llm_response(response)
            
        except Exception as e:
            logger.error(f"HuggingFace inference error: {e}")
            return self._get_fallback_response(text, str(e))
    
    def _load_huggingface_model(self):
        """Load HuggingFace model with proper configuration"""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch
        except ImportError as e:
            error_msg = """
╔══════════════════════════════════════════════════════════════════════════════╗
║               HUGGINGFACE TRANSFORMERS NOT INSTALLED!                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ The transformers library is required for HuggingFace models.                 ║
║                                                                              ║
║ To fix this, run:                                                            ║
║   pip install transformers torch accelerate                                  ║
║                                                                              ║
║ For GPU support (NVIDIA), also install:                                      ║
║   pip install torch --index-url https://download.pytorch.org/whl/cu118      ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
            logger.error(error_msg)
            raise RuntimeError(f"HuggingFace dependencies not installed: {e}")
        
        model_name = settings.HUGGINGFACE_MODEL
        
        # Detect GPU availability
        has_cuda = torch.cuda.is_available()
        if has_cuda:
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            logger.info(f"GPU detected: {gpu_name} ({gpu_memory:.1f} GB)")
        else:
            logger.info("No GPU detected, using CPU (this will be slower)")
        
        logger.info(f"Loading HuggingFace model: {model_name}")
        logger.info("This may take a few minutes on first run as the model downloads...")
        
        try:
            self._hf_tokenizer = AutoTokenizer.from_pretrained(model_name)
            
            # Configure model loading based on hardware
            if has_cuda:
                self._hf_model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float16,
                    device_map="auto"
                )
            else:
                # CPU mode - use float32
                self._hf_model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float32,
                    low_cpu_mem_usage=True
                )
            
            logger.info(f"Model loaded successfully!")
            
        except Exception as e:
            error_msg = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    FAILED TO LOAD HUGGINGFACE MODEL!                         ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ Model: {model_name[:60]:<60} ║
║                                                                              ║
║ Possible causes:                                                             ║
║ 1. Not enough RAM/VRAM - Try a smaller model                                 ║
║ 2. Network error - Check your internet connection                            ║
║ 3. Model doesn't exist - Verify model name on HuggingFace                    ║
║                                                                              ║
║ Smaller model alternatives:                                                  ║
║ - TinyLlama/TinyLlama-1.1B-Chat-v1.0 (recommended for 8GB RAM)              ║
║ - microsoft/phi-2 (requires ~8GB RAM)                                        ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
            logger.error(error_msg)
            raise
    
    def _build_prompt(self, text: str) -> str:
        """
        Build the prompt for document analysis
        
        Args:
            text: Document text
            
        Returns:
            Formatted prompt
        """
        return f"""You are a document analysis AI. Analyze the following document text and extract structured information.

DOCUMENT TEXT:
{text}

INSTRUCTIONS:
1. Identify the document type (Invoice, Contract, Receipt, or Unknown)
2. Extract relevant fields based on document type
3. Provide a confidence score (0-100) for your analysis
4. Return ONLY valid JSON, no other text

For INVOICE, extract: invoice_number, vendor, date, total_amount, due_date, items (if visible)
For CONTRACT, extract: parties, effective_date, contract_value, terms
For RECEIPT, extract: vendor, date, total_amount, items, payment_method

Respond with ONLY this JSON format:
{{
  "document_type": "Invoice|Contract|Receipt|Unknown",
  "confidence": 85,
  "fields": {{
    "field_name": "extracted_value"
  }}
}}

JSON Response:"""
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM response and extract JSON
        
        Args:
            response: Raw LLM response
            
        Returns:
            Parsed JSON or fallback response
        """
        if not response:
            return self._get_empty_response()
        
        # Try to find JSON in response
        json_patterns = [
            r'\{[\s\S]*\}',  # Match any JSON object
            r'```json\s*([\s\S]*?)\s*```',  # Match JSON in code blocks
            r'```\s*([\s\S]*?)\s*```',  # Match any code block
        ]
        
        for pattern in json_patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                try:
                    # Clean the match
                    json_str = match.strip()
                    if json_str.startswith('json'):
                        json_str = json_str[4:].strip()
                    
                    parsed = json.loads(json_str)
                    
                    # Validate structure
                    if self._validate_response(parsed):
                        return self._normalize_response(parsed)
                except json.JSONDecodeError:
                    continue
        
        # If no valid JSON found, try to parse the whole response
        try:
            parsed = json.loads(response.strip())
            if self._validate_response(parsed):
                return self._normalize_response(parsed)
        except json.JSONDecodeError:
            pass
        
        logger.warning("Could not parse LLM response as JSON")
        return self._get_empty_response()
    
    def _validate_response(self, data: Dict[str, Any]) -> bool:
        """
        Validate that response has required structure
        
        Args:
            data: Parsed JSON data
            
        Returns:
            True if valid
        """
        required_keys = ["document_type", "confidence", "fields"]
        return all(key in data for key in required_keys)
    
    def _normalize_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize and clean the response
        
        Args:
            data: Parsed response data
            
        Returns:
            Normalized response
        """
        # Normalize document type
        doc_type = str(data.get("document_type", "unknown")).lower()
        valid_types = ["invoice", "contract", "receipt", "unknown"]
        if doc_type not in valid_types:
            doc_type = "unknown"
        
        # Normalize confidence
        confidence = data.get("confidence", 0)
        try:
            confidence = float(confidence)
            confidence = max(0, min(100, confidence))
        except (ValueError, TypeError):
            confidence = 0
        
        # Normalize fields
        fields = data.get("fields", {})
        if not isinstance(fields, dict):
            fields = {}
        
        return {
            "document_type": doc_type.capitalize(),
            "confidence": confidence,
            "fields": fields
        }
    
    def _get_empty_response(self) -> Dict[str, Any]:
        """Get empty response structure"""
        return {
            "document_type": "Unknown",
            "confidence": 0,
            "fields": {}
        }
    
    def _get_fallback_response(self, text: str, error: str) -> Dict[str, Any]:
        """
        Get fallback response with basic keyword detection
        
        Args:
            text: Original document text
            error: Error message
            
        Returns:
            Fallback response with basic analysis
        """
        text_lower = text.lower()
        
        # Simple keyword-based detection
        doc_type = "Unknown"
        confidence = 30
        
        if any(word in text_lower for word in ["invoice", "inv #", "invoice number", "bill to"]):
            doc_type = "Invoice"
            confidence = 50
        elif any(word in text_lower for word in ["contract", "agreement", "party", "whereas"]):
            doc_type = "Contract"
            confidence = 50
        elif any(word in text_lower for word in ["receipt", "thank you", "transaction", "payment received"]):
            doc_type = "Receipt"
            confidence = 50
        
        # Extract basic fields using regex
        fields = self._extract_basic_fields(text, doc_type)
        
        return {
            "document_type": doc_type,
            "confidence": confidence,
            "fields": fields,
            "_fallback": True,
            "_error": error
        }
    
    def _extract_basic_fields(self, text: str, doc_type: str) -> Dict[str, Any]:
        """
        Extract basic fields using regex patterns
        
        Args:
            text: Document text
            doc_type: Detected document type
            
        Returns:
            Extracted fields
        """
        fields = {}
        
        # Date patterns
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(\w+ \d{1,2},? \d{4})',
            r'(\d{4}[/-]\d{2}[/-]\d{2})'
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                fields['date'] = match.group(1)
                break
        
        # Amount patterns
        amount_patterns = [
            r'\$\s*([\d,]+\.?\d*)',
            r'Total:?\s*\$?([\d,]+\.?\d*)',
            r'Amount:?\s*\$?([\d,]+\.?\d*)'
        ]
        for pattern in amount_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                fields['total_amount'] = match.group(1)
                break
        
        # Invoice number
        if doc_type == "Invoice":
            inv_patterns = [
                r'Invoice\s*#?\s*:?\s*(\w+)',
                r'INV[- ]?(\d+)',
                r'Invoice Number:?\s*(\w+)'
            ]
            for pattern in inv_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    fields['invoice_number'] = match.group(1)
                    break
        
        return fields


# Singleton instance
llm_service = LLMService()


async def analyze_document(text: str) -> Dict[str, Any]:
    """
    Main function to analyze a document
    
    Args:
        text: OCR extracted text
        
    Returns:
        Structured JSON with document type and extracted fields
    """
    return await llm_service.analyze_document(text)
