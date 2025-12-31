@echo off
cd /d "%~dp0"

echo.
echo ==== Instant Convert Setup (Windows) ====
echo This will:
echo   - Install Python 3 and FFmpeg via winget (if possible)
echo   - Install required Python packages
echo.

REM --- 1. Check that winget exists ---
where winget >nul 2>&1
if errorlevel 1 (
    echo ERROR: winget not found.
    echo Please update Windows or install Python + FFmpeg manually, then run Setup.bat again.
    goto pip_setup
)

REM --- 2. Install Python via winget (ID may vary on some systems) ---
echo.
echo Installing Python using winget (this may say already installed)...

winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements ^
  || winget install -e --id Python.Python.3.11 --accept-package-agreements --accept-source-agreements ^
  || echo Skipping Python install (no matching winget package or already installed).

REM --- 3. Install FFmpeg via winget ---
echo.
echo Installing FFmpeg using winget...

winget install -e --id Gyan.FFmpeg.Full --accept-package-agreements --accept-source-agreements ^
  || winget install -e --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements ^
  || winget install ffmpeg --accept-package-agreements --accept-source-agreements ^
  || echo Skipping FFmpeg install (no matching winget package or already installed).

echo.
echo Waiting a moment for installations to complete...
timeout /t 5 >nul

:pip_setup
echo.
echo Verifying Python...

where py >nul 2>&1
if errorlevel 1 (
    where python >nul 2>&1
    if errorlevel 1 (
        echo.
        echo ERROR: Python is still not available on PATH.
        echo Please install Python 3 from https://www.python.org/downloads/
        echo and check "Add Python to PATH", then run this script again.
        goto end
    ) else (
        set "PY=python"
    )
) else (
    set "PY=py"
)

%PY% --version

echo.
echo Verifying FFmpeg...

where ffmpeg >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg not found on PATH.
    echo The app needs FFmpeg. You may have to:
    echo   - Reboot, or
    echo   - Add FFmpeg's bin folder to PATH manually.
) else (
    ffmpeg -version | findstr /R /C:"^ffmpeg"
)

echo.
echo Installing Python packages using %PY%...

%PY% -m pip install --upgrade pip
%PY% -m pip install streamlit yt-dlp pathlib ffmpeg-python ffprobe

echo.
echo All done!
echo You can now run your app with:
echo   streamlit run your_script_name.py
echo.
:end
pause
