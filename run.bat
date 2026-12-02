@echo off
chcp 65001 >nul
setlocal EnableExtensions

set "ROOT_DIR=%~dp0"
set "VENV_PY=%ROOT_DIR%.venv\Scripts\python.exe"
set "BACKEND_DIR=%ROOT_DIR%project1_backend"
set "FRONTEND_DIR=%ROOT_DIR%project2_frontend"

echo ==============================================================
echo   HE THONG NHAN DANG ^& PHAN LOAI RAC THAI (7 LOP)
echo   Project 1: FastAPI Backend  - http://127.0.0.1:8000
echo   Project 2: React Frontend   - http://127.0.0.1:5173
echo ==============================================================
echo.

if not exist "%VENV_PY%" (
    echo [LOI] Khong tim thay moi truong ao .venv tai:
    echo       %VENV_PY%
    echo Hay tao .venv va cai thu vien truoc:
    echo       python -m venv .venv
    echo       .venv\Scripts\pip install -r project1_backend\requirements.txt
    echo.
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo [LOI] Khong tim thay Node.js / npm trong PATH.
    echo Hay cai dat Node.js ^(v18+^) roi chay lai.
    echo.
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\node_modules" (
    echo [1/3] Dang cai dat thu vien React ^(npm install^)...
    pushd "%FRONTEND_DIR%"
    call npm install
    if errorlevel 1 (
        popd
        echo [LOI] Cai dat npm that bai.
        pause
        exit /b 1
    )
    popd
)

echo [1/3] Dang khoi dong Project 1 - FastAPI Backend ^(cong 8000^)...
start "TrashPR Backend (8000)" /D "%BACKEND_DIR%" cmd /k ""%VENV_PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo [2/3] Dang khoi dong Project 2 - React Frontend ^(cong 5173^)...
start "TrashPR Frontend (5173)" /D "%FRONTEND_DIR%" cmd /k "npm run dev"

echo [3/3] Dang cho Backend nap mo hinh EfficientNet-B0...
set /a TRIES=0
:WAIT_BACKEND
set /a TRIES+=1
curl -sf http://127.0.0.1:8000/health >nul 2>&1
if not errorlevel 1 goto BACKEND_READY
if %TRIES% GEQ 30 goto BACKEND_TIMEOUT
timeout /t 1 /nobreak >nul
goto WAIT_BACKEND

:BACKEND_READY
echo       Backend da san sang!
timeout /t 1 /nobreak >nul
goto OPEN_BROWSER

:BACKEND_TIMEOUT
echo       [Canh bao] Backend khoi dong lau hon du kien, van mo trinh duyet...

:OPEN_BROWSER
echo.
echo Dang mo trinh duyet tai http://127.0.0.1:5173 ...
start "" "http://127.0.0.1:5173"

echo.
echo ==============================================================
echo   Web Demo   : http://127.0.0.1:5173
echo   Swagger UI : http://127.0.0.1:8000/docs
echo.
echo   De dung he thong: dong 2 cua so "TrashPR Backend" va
echo   "TrashPR Frontend" ^(hoac bam Ctrl+C trong moi cua so^).
echo ==============================================================
echo.
pause
