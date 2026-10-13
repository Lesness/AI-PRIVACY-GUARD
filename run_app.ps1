Write-Host "Starting Backend API..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; ..\venv\Scripts\uvicorn.exe main:app --reload"

Write-Host "Starting Streamlit Frontend..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\venv\Scripts\streamlit.exe run frontend\app.py"
