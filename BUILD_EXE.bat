@echo off
setlocal
title SmartObf-CLI v1.1 Builder

cd /d "%~dp0"

echo.
echo  ================================================
echo       SmartObf-CLI v1.1 - Vtexx-Studios
echo  ================================================
echo.

echo [CHECK] Checking Python installation...

where py >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python launcher "py" was not found.
    echo Install Python 3.10 or newer and enable Add Python to PATH.
    goto :error
)

py -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 (
    echo [ERROR] Python 3.10 or newer is required.
    goto :error
)

if not exist "SmartObf-CLI.py" (
    echo [ERROR] SmartObf-CLI.py was not found.
    echo Make sure this BAT file is in the project folder.
    goto :error
)

if not exist "requirements.txt" (
    echo [ERROR] requirements.txt was not found.
    goto :error
)

echo.
echo [1/4] Installing build dependencies...

py -m pip install --upgrade pip
if errorlevel 1 goto :error

py -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :error

echo.
echo [2/4] Cleaning previous build...

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist SmartObf-CLI.spec del /q SmartObf-CLI.spec

echo.
echo [3/4] Building EXE...

if exist "Vtexx-Studios-Logo.ico" (
    py -m PyInstaller --noconfirm --clean --onefile --console --name "SmartObf-CLI" --icon "Vtexx-Studios-Logo.ico" --collect-all cryptography "SmartObf-CLI.py"
) else (
    echo [INFO] Logo ICO not found.
    echo Building with the default Windows icon...
    py -m PyInstaller --noconfirm --clean --onefile --console --name "SmartObf-CLI" --collect-all cryptography "SmartObf-CLI.py"
)

if errorlevel 1 goto :error

if not exist "dist\SmartObf-CLI.exe" (
    echo [ERROR] EXE output was not created.
    goto :error
)

echo.
echo [4/4] Build complete!
echo.
echo EXE location:
echo %CD%\dist\SmartObf-CLI.exe
echo.
echo You can now test the executable.
echo.
pause
exit /b 0

:error
echo.
echo [ERROR] Build failed.
echo Check the error message above.
echo.
pause
exit /b 1
