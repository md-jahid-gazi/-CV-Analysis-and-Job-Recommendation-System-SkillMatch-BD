@echo off
setlocal
cd /d "%~dp0"
echo [1/4] Checking Python 3.10...
py -3.10 --version
if errorlevel 1 (
  echo ERROR: Python 3.10 is not installed or the py launcher cannot find it.
  echo Install Python 3.10.x from python.org and enable the Python Launcher.
  pause
  exit /b 1
)
echo [2/4] Creating virtual environment...
if not exist .venv py -3.10 -m venv .venv
if errorlevel 1 goto :error
call .venv\Scripts\activate.bat
echo [3/4] Installing project dependencies...
python -m pip install --upgrade pip
if errorlevel 1 goto :error
pip install -r requirements.txt
if errorlevel 1 goto :error
echo [4/4] Creating data folders...
if not exist data\job_pdfs mkdir data\job_pdfs
if not exist data\processed mkdir data\processed
if not exist models mkdir models
if not exist mlruns mkdir mlruns
echo.
echo Setup completed. Put your job circular PDFs in data\job_pdfs.
echo OCR for scanned PDFs requires Tesseract with eng and ben language packs.
pause
exit /b 0
:error
echo Setup failed. Read the error above, fix it, and run this file again.
pause
exit /b 1
