@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\activate.bat (
  echo Run run_setup_windows.bat first.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m src.extraction.run_extraction
if errorlevel 1 echo Extraction failed. Check the error above.
pause
