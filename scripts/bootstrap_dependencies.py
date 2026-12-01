"""Install/check SkillMatch BD Python dependencies using the active interpreter."""
from __future__ import annotations
import importlib.util
import subprocess
from pathlib import Path
import sys

PACKAGES = {
    "numpy": "numpy", "pandas": "pandas", "scipy": "scipy",
    "sklearn": "scikit-learn", "joblib": "joblib", "streamlit": "streamlit",
    "fitz": "pymupdf", "pdfplumber": "pdfplumber", "docx": "python-docx",
    "docx2txt": "docx2txt", "bs4": "beautifulsoup4", "lxml": "lxml",
    "PIL": "Pillow", "pytesseract": "pytesseract", "striprtf": "striprtf",
    "odf": "odfpy", "openpyxl": "openpyxl", "tqdm": "tqdm",
    "matplotlib": "matplotlib", "mlflow": "mlflow",
}

def ensure_python_dependencies(require_all: bool = True) -> list[str]:
    missing = [pip_name for module, pip_name in PACKAGES.items()
               if importlib.util.find_spec(module) is None]
    if missing:
        print("SkillMatch BD: installing missing Python packages:", ", ".join(missing), flush=True)
        root = Path(__file__).resolve().parents[1]
        requirements = root / "requirements.txt"
        cmd = [sys.executable, "-m", "pip", "install", "-r", str(requirements)]
        result = subprocess.run(cmd, check=False)
        if result.returncode != 0:
            # Fallback installs only missing packages, useful when optional pins conflict.
            subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
    else:
        print("SkillMatch BD: Python dependencies already installed.", flush=True)
    still_missing = [module for module in PACKAGES if importlib.util.find_spec(module) is None]
    if still_missing and require_all:
        raise RuntimeError("Still missing modules: " + ", ".join(still_missing))
    return still_missing

if __name__ == "__main__":
    ensure_python_dependencies()
