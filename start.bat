@echo off
setlocal
cd /d "%~dp0"

set "PYEXE="

rem --- 1) verify a REAL python (skip the Windows Store stub) ---
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "PYEXE=python"

rem --- 2) fallback: WorkBuddy bundled Python ---
if not defined PYEXE (
    for /d %%d in ("%USERPROFILE%\.workbuddy\binaries\python\versions\*") do (
        if exist "%%d\python.exe" if not defined PYEXE set "PYEXE=%%d\python.exe"
    )
)

if not defined PYEXE (
    echo [ERROR] Python 3 not found.
    echo.
    echo Please install Python 3 from:
    echo     https://www.python.org/downloads/
    echo During installation, check "Add python.exe to PATH".
    echo.
    pause
    exit /b 1
)

echo Starting logistics tracker...
echo Query page : http://localhost:3000
echo Admin panel: http://localhost:3000/admin.html
echo Press Ctrl+C to stop, or close this window.
echo.
"%PYEXE%" server.py
pause
