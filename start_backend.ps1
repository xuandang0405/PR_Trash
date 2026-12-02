# Chạy Project 1: FastAPI Backend (cổng 8000)
Set-Location "$PSScriptRoot\project1_backend"
& "$PSScriptRoot\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
