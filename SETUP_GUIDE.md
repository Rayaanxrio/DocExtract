# DocExtract - Complete Setup Guide (Windows)

This guide walks you through setting up DocExtract from scratch using **HuggingFace** for the LLM and **Tesseract OCR** for text extraction.

---

## 📋 Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Tesseract OCR Setup](#2-tesseract-ocr-setup)
3. [Poppler Setup (PDF Support)](#3-poppler-setup-pdf-support)
4. [Python Backend Setup](#4-python-backend-setup)
5. [HuggingFace Configuration](#5-huggingface-configuration)
6. [Frontend Setup](#6-frontend-setup)
7. [Running the Application](#7-running-the-application)
8. [Testing Your Setup](#8-testing-your-setup)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Prerequisites

### Check if you have these installed:

Open PowerShell and run:

```powershell
# Check Python version (need 3.10+)
python --version

# Check Node.js version (need 18+)
node --version

# Check npm
npm --version
```

### If not installed:

**Python 3.10+:**
```powershell
# Using winget
winget install Python.Python.3.11

# Or download from: https://www.python.org/downloads/
# IMPORTANT: Check "Add Python to PATH" during installation!
```

**Node.js 18+:**
```powershell
# Using winget
winget install OpenJS.NodeJS.LTS

# Or download from: https://nodejs.org/
```

After installing, **restart PowerShell** and verify installations.

---

## 2. Tesseract OCR Setup

### Step 1: Verify Tesseract Installation

You mentioned you installed Tesseract. Let's verify it's working:

```powershell
# Try running tesseract
tesseract --version
```

**If this works**, you'll see version info like:
```
tesseract v5.3.0
 leptonica-1.82.0
  ...
```

**If you get "command not found"**, Tesseract isn't in your PATH.

### Step 2: Find Tesseract Installation Path

Tesseract is typically installed in one of these locations:
- `C:\Program Files\Tesseract-OCR\`
- `C:\Program Files (x86)\Tesseract-OCR\`
- `C:\Users\<YourUsername>\AppData\Local\Programs\Tesseract-OCR\`

Open File Explorer and check these paths. Look for `tesseract.exe`.

### Step 3: Add Tesseract to System PATH

**Option A: Using System Settings (Recommended)**

1. Press `Win + R`, type `sysdm.cpl`, press Enter
2. Go to **Advanced** tab
3. Click **Environment Variables**
4. Under **System variables**, find and select **Path**
5. Click **Edit**
6. Click **New**
7. Add the Tesseract folder path (e.g., `C:\Program Files\Tesseract-OCR`)
8. Click **OK** on all dialogs
9. **Restart PowerShell**

**Option B: Using PowerShell (Temporary for current session)**
```powershell
$env:Path += ";C:\Program Files\Tesseract-OCR"
```

### Step 4: Verify Tesseract is Working

```powershell
# Should now work
tesseract --version

# Check available languages
tesseract --list-langs
```

You should see at least `eng` (English) in the languages list.

### Step 5: Note the Full Path to tesseract.exe

We'll need this for the backend configuration:
```powershell
# Find the exact path
where.exe tesseract
```

Example output: `C:\Program Files\Tesseract-OCR\tesseract.exe`

**Write this path down - you'll need it later!**

---

## 3. Poppler Setup (PDF Support)

Poppler is required to convert PDF pages to images for OCR.

### Step 1: Download Poppler

1. Go to: https://github.com/oschwartz10612/poppler-windows/releases
2. Download the latest release (e.g., `Release-24.02.0-0.zip`)
3. Extract the ZIP file

### Step 2: Move to a Permanent Location

```powershell
# Create a folder for Poppler
mkdir "C:\Program Files\Poppler"

# Move the extracted contents there
# Or use File Explorer to move the extracted folder
```

Your folder structure should look like:
```
C:\Program Files\Poppler\
├── bin\
│   ├── pdftoppm.exe      <- This is what we need
│   ├── pdfinfo.exe
│   └── ... other files
├── include\
├── lib\
└── share\
```

### Step 3: Add Poppler to System PATH

1. Press `Win + R`, type `sysdm.cpl`, press Enter
2. Go to **Advanced** tab → **Environment Variables**
3. Under **System variables**, find **Path** → **Edit**
4. Click **New**
5. Add: `C:\Program Files\Poppler\bin` (or wherever you put it)
6. Click **OK** on all dialogs
7. **Restart PowerShell**

### Step 4: Verify Poppler is Working

```powershell
# Should show version info
pdftoppm -v
```

---

## 4. Python Backend Setup

### Step 1: Navigate to Project Directory

```powershell
cd D:\Doc_Extract
```

### Step 2: Create Python Virtual Environment

```powershell
cd backend

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1
```

**Note:** If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

When activated, you'll see `(venv)` at the start of your prompt:
```
(venv) PS D:\Doc_Extract\backend>
```

### Step 3: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### Step 4: Install Dependencies

```powershell
pip install -r requirements.txt
```

This will install:
- FastAPI (web framework)
- SQLAlchemy (database)
- pytesseract (OCR)
- pdf2image (PDF processing)
- Pillow (image processing)
- transformers (HuggingFace)
- torch (PyTorch for AI)
- And more...

**This may take 10-15 minutes** as PyTorch and Transformers are large packages.

### Step 5: Create Environment Configuration

```powershell
# Copy the example file
copy .env.example .env
```

### Step 6: Edit the .env File

Open `D:\Doc_Extract\backend\.env` in a text editor (Notepad, VS Code, etc.) and update it:

```env
# Application
APP_NAME=DocExtract
APP_VERSION=1.0.0
DEBUG=true

# Database (SQLite for simplicity)
DATABASE_URL=sqlite+aiosqlite:///./docextract.db

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=52428800
ALLOWED_EXTENSIONS=["pdf", "jpg", "jpeg", "png"]

# =============================================================================
# TESSERACT OCR CONFIGURATION
# =============================================================================
# IMPORTANT: Update this path to match YOUR Tesseract installation!
# Find it by running: where.exe tesseract
# =============================================================================
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe

OCR_LANGUAGE=eng
PDF_DPI=300

# =============================================================================
# LLM CONFIGURATION - Using HuggingFace
# =============================================================================
LLM_PROVIDER=huggingface

# Ollama settings (not used, but kept for reference)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# HuggingFace Model - Choose one:
# Option 1: TinyLlama (Smaller, faster, ~2GB download)
HUGGINGFACE_MODEL=TinyLlama/TinyLlama-1.1B-Chat-v1.0

# Option 2: Phi-2 (Better quality, ~5GB download)
# HUGGINGFACE_MODEL=microsoft/phi-2

# Option 3: Mistral 7B Instruct (Best quality, ~14GB, needs GPU)
# HUGGINGFACE_MODEL=mistralai/Mistral-7B-Instruct-v0.2

# =============================================================================
# Processing Settings
# =============================================================================
LLM_TIMEOUT=300
LLM_MAX_TOKENS=2048
BATCH_SIZE=5
CONFIDENCE_THRESHOLD=70.0
```

**⚠️ CRITICAL: Update `TESSERACT_CMD` to match your actual Tesseract path!**

---

## 5. HuggingFace Configuration

### Understanding the Model Options

| Model | Size | RAM Required | Quality | Speed |
|-------|------|--------------|---------|-------|
| TinyLlama-1.1B | ~2GB | 8GB | Good | Fast |
| Phi-2 | ~5GB | 12GB | Better | Medium |
| Mistral-7B | ~14GB | 24GB+ | Best | Slow (needs GPU) |

**For most users, start with TinyLlama** - it's already configured.

### First-Time Model Download

The first time you run the backend, HuggingFace will automatically download the model. This happens once and may take:
- TinyLlama: ~5-10 minutes
- Phi-2: ~10-20 minutes

The model is cached in `C:\Users\<YourUsername>\.cache\huggingface\`

### Optional: Pre-download the Model

If you want to download the model before running:

```powershell
# Make sure venv is activated
cd D:\Doc_Extract\backend
.\venv\Scripts\Activate.ps1

# Download TinyLlama
python -c "from transformers import AutoModelForCausalLM, AutoTokenizer; AutoTokenizer.from_pretrained('TinyLlama/TinyLlama-1.1B-Chat-v1.0'); AutoModelForCausalLM.from_pretrained('TinyLlama/TinyLlama-1.1B-Chat-v1.0')"
```

### GPU Acceleration (Optional)

If you have an NVIDIA GPU and want faster processing:

```powershell
# Uninstall CPU-only PyTorch
pip uninstall torch

# Install CUDA version (for NVIDIA GPUs)
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

Check if GPU is detected:
```powershell
python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

---

## 6. Frontend Setup

### Step 1: Navigate to Frontend Directory

Open a **new PowerShell window**:

```powershell
cd D:\Doc_Extract\frontend
```

### Step 2: Install Node.js Dependencies

```powershell
npm install
```

This installs React, Next.js, Tailwind CSS, and other frontend packages.

### Step 3: Create Environment File (Optional)

```powershell
copy .env.local.example .env.local
```

The default settings should work. Only edit if your backend runs on a different port.

---

## 7. Running the Application

You need **3 terminal windows** open:

### Terminal 1: Backend Server

```powershell
cd D:\Doc_Extract\backend

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the server
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     ✅ Database initialized
```

**First run note:** If using HuggingFace, you'll see model download progress on first document processing.

### Terminal 2: Frontend Server

```powershell
cd D:\Doc_Extract\frontend

# Run the development server
npm run dev
```

You should see:
```
▲ Next.js 14.1.0
- Local:        http://localhost:3000
- Ready in 2.3s
```

### Terminal 3: Keep Free for Commands

Use this for any additional commands you need to run.

---

## 8. Testing Your Setup

### Step 1: Open the Application

Open your browser and go to: **http://localhost:3000**

You should see the DocExtract landing page.

### Step 2: Check Backend Health

Open: **http://localhost:8000/api/health**

You should see:
```json
{
  "status": "healthy",
  "database": "connected",
  "ocr": "ready",
  "llm": "ready"
}
```

### Step 3: Check API Documentation

Open: **http://localhost:8000/docs**

This shows all available API endpoints.

### Step 4: Test with a Sample Document

1. Click "Get Started" or go to Upload
2. Drag and drop one of the sample files from `D:\Doc_Extract\samples\`
   - Or create a simple PDF/image with text
3. Wait for processing (first time may take 2-3 minutes as model loads)
4. Check the Documents page to see results

### Step 5: Verify OCR is Working

You can test OCR directly:

```powershell
cd D:\Doc_Extract\backend
.\venv\Scripts\Activate.ps1

python -c "
import pytesseract
from PIL import Image

# Set the path (update if needed)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Create a test image with text
img = Image.new('RGB', (200, 50), color='white')
from PIL import ImageDraw
draw = ImageDraw.Draw(img)
draw.text((10, 10), 'Hello DocExtract!', fill='black')
img.save('test_ocr.png')

# Test OCR
text = pytesseract.image_to_string(Image.open('test_ocr.png'))
print('OCR Result:', text.strip())
print('✅ OCR is working!' if 'Hello' in text else '❌ OCR failed')
"
```

---

## 9. Troubleshooting

### Problem: "tesseract is not recognized"

**Solution:** Tesseract is not in your PATH.

1. Find where Tesseract is installed
2. Add that folder to your system PATH (see Section 2)
3. Restart PowerShell

Or set it directly in `.env`:
```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### Problem: "pdftoppm is not recognized"

**Solution:** Poppler is not installed or not in PATH.

1. Download Poppler (see Section 3)
2. Add `bin` folder to PATH
3. Restart PowerShell

### Problem: "CUDA out of memory" or Slow Processing

**Solution:** The model is too large for your GPU/RAM.

1. Use a smaller model in `.env`:
```env
HUGGINGFACE_MODEL=TinyLlama/TinyLlama-1.1B-Chat-v1.0
```

2. Force CPU mode by editing `backend/services/llm_service.py`:
```python
# Find this line:
device_map="auto" if torch.cuda.is_available() else None

# Change to:
device_map=None
```

### Problem: "Module not found" Errors

**Solution:** Virtual environment not activated or packages not installed.

```powershell
cd D:\Doc_Extract\backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Problem: Frontend Shows "Failed to fetch"

**Solution:** Backend is not running or CORS issue.

1. Make sure backend is running on port 8000
2. Check backend terminal for errors
3. Verify http://localhost:8000 is accessible

### Problem: Very Low Confidence Scores

**Solution:** OCR quality issues.

1. Increase DPI in `.env`:
```env
PDF_DPI=400
```

2. Ensure documents are clear and not skewed
3. For handwritten text, OCR may struggle - typed text works best

### Problem: "Execution Policy" Error in PowerShell

**Solution:** Run this once:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📝 Quick Reference Commands

### Start Everything (Run in Order)

**Terminal 1 - Backend:**
```powershell
cd D:\Doc_Extract\backend
.\venv\Scripts\Activate.ps1
python main.py
```

**Terminal 2 - Frontend:**
```powershell
cd D:\Doc_Extract\frontend
npm run dev
```

### Stop Everything

Press `Ctrl+C` in each terminal.

### Check Logs

Backend logs appear in Terminal 1. Look for errors there if something fails.

---

## ✅ Setup Checklist

- [ ] Python 3.10+ installed
- [ ] Node.js 18+ installed
- [ ] Tesseract installed and in PATH
- [ ] Poppler installed and in PATH
- [ ] Backend virtual environment created
- [ ] Backend dependencies installed
- [ ] `.env` file configured with correct Tesseract path
- [ ] `.env` file set to use HuggingFace
- [ ] Frontend dependencies installed
- [ ] Backend server starts without errors
- [ ] Frontend server starts without errors
- [ ] Can access http://localhost:3000
- [ ] Can access http://localhost:8000/docs
- [ ] Test upload works

---

## 🎉 You're Done!

If all checklist items are complete, DocExtract is ready to use!

**Access Points:**
- **Application:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/api/health

**Need Help?**
- Check the Troubleshooting section above
- Review error messages in terminal windows
- Ensure all paths in `.env` are correct for your system
