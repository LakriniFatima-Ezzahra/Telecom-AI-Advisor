@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv
  if errorlevel 1 goto erreur
)
.venv\Scripts\python.exe -c "import streamlit,pymupdf" 2>nul
if errorlevel 1 (
  .venv\Scripts\python.exe -m pip install -r local.txt
  if errorlevel 1 goto erreur
)
.venv\Scripts\python.exe -m streamlit run app.py
if not errorlevel 1 exit /b
:erreur
echo Verifiez Python 3.11 ou 3.12, la connexion et le message ci-dessus.
pause
