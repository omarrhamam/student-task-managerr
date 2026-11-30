@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>&1
    if errorlevel 1 (
        python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
    if errorlevel 1 goto :python_error
)

".venv\Scripts\python.exe" -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installing the app's Python package...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :install_error
)

start "" /b powershell.exe -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:5000'"
echo Starting Studywell. Keep this window open while you use the app.
".venv\Scripts\python.exe" main.py
goto :end

:python_error
echo Could not create the Python environment. Install Python 3.10 or later, then try again.
pause
goto :end

:install_error
echo Could not install dependencies. Check your internet connection and try again.
pause

:end
endlocal
