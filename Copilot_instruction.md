# DocExtract – Implementation Instructions

This document provides complete setup and implementation instructions for the DocExtract system.

DocExtract is a fully local AI-powered document processing web application that:

- Accepts bulk uploads (PDF, JPG, PNG)
- Extracts text using Tesseract OCR
- Processes text using a locally hosted LLM
- Extracts structured JSON data
- Allows document review and editing
- Supports intelligent grouping
- Exports data to CSV and JSON
- Runs entirely offline (no paid APIs)

---

# 1. System Requirements

## Minimum Hardware
- 8GB RAM (16GB recommended)
- Multi-core CPU
- 10GB free disk space

## Software Requirements
- Python 3.10+
- Node.js 18+
- PostgreSQL (optional; SQLite supported)
- Tesseract OCR installed system-wide
- Ollama (if using Ollama LLM option)

---

# 2. Project Structure

project-root/
│
├── backend/
│ ├── main.py
│ ├── database.py
│ ├── schemas.py
│ ├── models/
│ ├── routers/
│ ├── services/
│ │ ├── ocr_service.py
│ │ ├── llm_service.py
│ │ ├── extraction_service.py
│ └── utils.py
│
├── frontend/
│ ├── app/ or src/
│ ├── components/
│ ├── pages/
│ └── styles/
│