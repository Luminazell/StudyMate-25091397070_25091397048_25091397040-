@echo off
cd /d "%~dp0"
echo Menyiapkan StudyMate...
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt -q
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
echo Server berjalan di http://127.0.0.1:5000  (tekan Ctrl+C untuk berhenti)
python app.py
pause
