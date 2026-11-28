@echo off
setlocal
cd /d "%~dp0"

if exist "bridge\ConcertBridge.exe" (
    python bridge\install_mod.py >nul 2>&1
    start "" "bridge\ConcertBridge.exe" --daemon --show %*
    exit /b 0
)

where py >nul 2>&1
if %errorlevel%==0 (
    set "PYCMD=py -3"
) else (
    where python >nul 2>&1
    if %errorlevel%==0 (
        set "PYCMD=python"
    ) else (
        echo [FEHLER] Python 3.10+ nicht gefunden. Bitte von https://www.python.org/downloads/ installieren.
        pause
        exit /b 1
    )
)

%PYCMD% -c "import PySide6, PIL, requests" >nul 2>&1
if not %errorlevel%==0 (
    echo [Konzert der Maechte] Installiere benoetigte Python-Pakete (PySide6, Pillow, requests)...
    %PYCMD% -m pip install -r bridge\requirements.txt
)

%PYCMD% bridge\install_mod.py
%PYCMD% bridge\concert_bridge.py --daemon --show %*
