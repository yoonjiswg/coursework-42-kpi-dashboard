@echo off
setlocal
cd /d "%~dp0" || goto fail
title KPI Dashboard - Demo
if not exist "demo.py" goto fail
if not exist "requirements.txt" goto fail
set "VPY=.venv\Scripts\python.exe"
if exist "%VPY%" goto deps
python -c "import sys; assert sys.version_info >= (3,12)" >nul 2>&1
if not errorlevel 1 (
    python -m venv .venv || goto fail
) else (
    py -3 -c "import sys; assert sys.version_info >= (3,12)" >nul 2>&1
    if errorlevel 1 (
        echo Install Python 3.12 or newer from https://www.python.org/downloads/
        goto fail
    )
    py -3 -m venv .venv || goto fail
)
:deps
 echo Checking dependencies...
"%VPY%" -c "import importlib.metadata as m; from pathlib import Path; assert all(m.version(n)==v for n,v in (line.strip().split('==') for line in Path('requirements.txt').read_text().splitlines() if line.strip()))" >nul 2>&1
if errorlevel 1 (
    "%VPY%" -m pip install -r requirements.txt || goto fail
)
"%VPY%" -m pip check || goto fail
"%VPY%" -c "from pathlib import Path; import secrets; p=Path('.env'); p.write_text('SECRET_KEY='+secrets.token_hex(32)+'\n', encoding='utf-8') if not p.exists() else None" || goto fail
 echo Starting demo at http://127.0.0.1:5000
 echo Keep this window open. Press Ctrl+C to stop.
"%VPY%" -c "import socket,threading,urllib.request,webbrowser,time; from demo import main; s=socket.socket(); s.bind(('127.0.0.1',5000)); s.close(); exec('def open_browser():\n for _ in range(60):\n  try:\n   urllib.request.urlopen(\'http://127.0.0.1:5000/\',timeout=1).close()\n   webbrowser.open(\'http://127.0.0.1:5000/\')\n   return\n  except OSError:\n   time.sleep(1)'); threading.Thread(target=open_browser,daemon=True).start(); main(['--serve'])" || goto fail
exit /b 0
:fail
echo.
echo Setup or launch failed. Check the messages above.
echo If port 5000 is busy, stop the other application first.
pause
exit /b 1
