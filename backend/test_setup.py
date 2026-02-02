"""
DocExtract - Setup Verification Script
Run this script to verify all dependencies are correctly installed.

Usage: python test_setup.py
"""

import sys
import os

def print_header(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_success(msg):
    print(f"  ✓ {msg}")

def print_error(msg):
    print(f"  ✗ {msg}")

def print_warning(msg):
    print(f"  ⚠ {msg}")

def print_info(msg):
    print(f"    {msg}")

def check_python():
    """Check Python version"""
    print_header("PYTHON VERSION")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
    else:
        print_error(f"Python {version.major}.{version.minor}.{version.micro} (3.10+ required)")
        return False
    return True

def check_tesseract():
    """Check Tesseract OCR installation"""
    print_header("TESSERACT OCR")
    
    try:
        import pytesseract
        
        # Try common Windows paths
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
        ]
        
        tesseract_found = False
        tesseract_path = None
        
        # Check if tesseract is in PATH
        try:
            version = pytesseract.get_tesseract_version()
            print_success(f"Tesseract found in PATH (version {version})")
            tesseract_found = True
        except:
            pass
        
        # Check common paths
        if not tesseract_found:
            for path in common_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    tesseract_path = path
                    try:
                        version = pytesseract.get_tesseract_version()
                        print_success(f"Tesseract found at: {path}")
                        print_info(f"Version: {version}")
                        tesseract_found = True
                        break
                    except:
                        pass
        
        if not tesseract_found:
            print_error("Tesseract NOT FOUND!")
            print_info("")
            print_info("To fix this:")
            print_info("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
            print_info("2. Install it (note the installation path)")
            print_info("3. Update your .env file with:")
            print_info('   TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe')
            return False, None
        
        return True, tesseract_path
        
    except ImportError:
        print_error("pytesseract not installed!")
        print_info("Run: pip install pytesseract")
        return False, None

def check_poppler():
    """Check Poppler installation (required for PDF processing)"""
    print_header("POPPLER (PDF SUPPORT)")
    
    try:
        from pdf2image import convert_from_path
        from pdf2image.exceptions import PDFPageCountError
        
        # Check if poppler is available
        import shutil
        pdftoppm_path = shutil.which("pdftoppm")
        
        if pdftoppm_path:
            print_success(f"Poppler found at: {pdftoppm_path}")
            return True
        
        # Check common Windows paths
        common_paths = [
            r"C:\Program Files\poppler\Library\bin",
            r"C:\poppler\Library\bin",
            os.path.expanduser(r"~\poppler\Library\bin"),
        ]
        
        for path in common_paths:
            if os.path.exists(os.path.join(path, "pdftoppm.exe")):
                print_success(f"Poppler found at: {path}")
                print_warning("Make sure this path is in your system PATH")
                return True
        
        print_warning("Poppler NOT FOUND (required for PDF processing)")
        print_info("")
        print_info("To install Poppler on Windows:")
        print_info("1. Download from: https://github.com/oschwartz10612/poppler-windows/releases")
        print_info("2. Extract to C:\\poppler")
        print_info("3. Add C:\\poppler\\Library\\bin to your PATH")
        print_info("")
        print_info("Note: Image files (PNG, JPG) will still work without Poppler")
        return False
        
    except ImportError:
        print_error("pdf2image not installed!")
        print_info("Run: pip install pdf2image")
        return False

def check_huggingface():
    """Check HuggingFace Transformers installation"""
    print_header("HUGGINGFACE TRANSFORMERS")
    
    try:
        import transformers
        print_success(f"transformers version: {transformers.__version__}")
    except ImportError:
        print_error("transformers not installed!")
        print_info("Run: pip install transformers")
        return False
    
    try:
        import torch
        print_success(f"torch version: {torch.__version__}")
        
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print_success(f"CUDA available: {gpu_name} ({gpu_memory:.1f} GB)")
        else:
            print_warning("CUDA not available - using CPU (slower)")
            print_info("For GPU support, install PyTorch with CUDA:")
            print_info("pip install torch --index-url https://download.pytorch.org/whl/cu118")
    except ImportError:
        print_error("torch not installed!")
        print_info("Run: pip install torch")
        return False
    
    try:
        import accelerate
        print_success(f"accelerate version: {accelerate.__version__}")
    except ImportError:
        print_warning("accelerate not installed (recommended for better performance)")
        print_info("Run: pip install accelerate")
    
    return True

def check_other_deps():
    """Check other required dependencies"""
    print_header("OTHER DEPENDENCIES")
    
    all_ok = True
    
    deps = [
        ("fastapi", "FastAPI web framework"),
        ("uvicorn", "ASGI server"),
        ("sqlalchemy", "Database ORM"),
        ("aiosqlite", "Async SQLite"),
        ("PIL", "Image processing (Pillow)"),
        ("httpx", "HTTP client"),
        ("pydantic", "Data validation"),
    ]
    
    for module, desc in deps:
        try:
            __import__(module)
            print_success(f"{desc}")
        except ImportError:
            print_error(f"{desc} - not installed")
            all_ok = False
    
    return all_ok

def check_env_file():
    """Check if .env file exists"""
    print_header("CONFIGURATION")
    
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    env_example_path = os.path.join(os.path.dirname(__file__), ".env.example")
    
    if os.path.exists(env_path):
        print_success(".env file exists")
        
        # Check key settings
        from dotenv import load_dotenv
        load_dotenv(env_path)
        
        llm_provider = os.getenv("LLM_PROVIDER", "huggingface")
        print_info(f"LLM_PROVIDER: {llm_provider}")
        
        tesseract_cmd = os.getenv("TESSERACT_CMD", "")
        if tesseract_cmd:
            print_info(f"TESSERACT_CMD: {tesseract_cmd}")
        
        return True
    else:
        print_warning(".env file not found")
        if os.path.exists(env_example_path):
            print_info("Copy .env.example to .env:")
            print_info("  copy .env.example .env")
        return False

def test_ocr():
    """Test OCR functionality"""
    print_header("OCR TEST")
    
    try:
        import pytesseract
        from PIL import Image
        import io
        
        # Create a simple test image with text
        img = Image.new('RGB', (200, 50), color='white')
        
        # Try to OCR it (should return empty or minimal text)
        text = pytesseract.image_to_string(img)
        print_success("OCR is working!")
        return True
    except Exception as e:
        print_error(f"OCR test failed: {e}")
        return False

def main():
    print("\n" + "=" * 60)
    print("      DocExtract - Setup Verification")
    print("=" * 60)
    
    results = {}
    
    results["python"] = check_python()
    results["tesseract"], tesseract_path = check_tesseract()
    results["poppler"] = check_poppler()
    results["huggingface"] = check_huggingface()
    results["other_deps"] = check_other_deps()
    results["env_file"] = check_env_file()
    
    if results["tesseract"]:
        results["ocr_test"] = test_ocr()
    
    # Summary
    print_header("SUMMARY")
    
    all_critical_ok = results["python"] and results["tesseract"] and results["huggingface"] and results["other_deps"]
    
    if all_critical_ok:
        print_success("All critical dependencies are installed!")
        print_info("")
        if not results["poppler"]:
            print_warning("Poppler not found - PDF support disabled")
            print_info("Install Poppler to enable PDF processing")
        print_info("")
        print_info("You can now start the server:")
        print_info("  python -m uvicorn main:app --reload")
    else:
        print_error("Some dependencies are missing!")
        print_info("")
        print_info("Please install missing dependencies and run this script again.")
    
    print("\n")

if __name__ == "__main__":
    main()
