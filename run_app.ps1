Write-Host "Starting Backend API..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\venv\Scripts\uvicorn.exe backend.main:app --reload --host 0.0.0.0 --port 8000"

Write-Host "Starting Streamlit Frontend..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$env:PRIVACY_GUARD_API_URL='http://localhost:8000'; .\venv\Scripts\streamlit.exe run frontend\app.py"
