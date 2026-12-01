@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\activate.bat (
  echo First run run_setup_windows.bat.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
echo Starting PDF extraction and indexing...
python -m src.extraction.run_extraction
if errorlevel 1 (
  echo Extraction failed. Application will not start.
  pause
  exit /b 1
)
echo Starting SkillMatch BD web app...
streamlit run app\app.py
