@echo off
setlocal enabledelayedexpansion
title AETHER - One-Click Builder
color 0D

echo.
echo  ============================================================
echo                     AETHER ONE-CLICK BUILDER
echo            Builds Portable + Installer in one go
echo  ============================================================
echo.

REM ==========================================
REM  PATHS (auto-detect Inno Setup)
REM ==========================================
set "INNO_PATHS=C:\Program Files\Inno Setup 7\ISCC.exe;C:\Program Files (x86)\Inno Setup 7\ISCC.exe;C:\Program Files\Inno Setup 6\ISCC.exe;C:\Program Files (x86)\Inno Setup 6\ISCC.exe;C:\Program Files\Inno Setup 5\ISCC.exe;C:\Program Files (x86)\Inno Setup 5\ISCC.exe"

set "INNO_PATH="
for %%P in ("%INNO_PATHS:;=" "%") do (
    if exist %%P (
        set "INNO_PATH=%%~P"
        goto :inno_found
    )
)

:inno_found
if "%INNO_PATH%"=="" (
    echo  [X] Inno Setup not found!
    echo      Download from: https://jrsoftware.org/isdl.php
    pause
    exit /b 1
)
echo  [OK] Inno Setup found: %INNO_PATH%
echo.

REM ==========================================
REM  Check Python
REM ==========================================
python --version >nul 2>&1
if errorlevel 1 (
    echo  [X] Python not found! Install from python.org
    pause
    exit /b 1
)
echo  [OK] Python ready
echo.

REM ==========================================
REM  Read current version
REM ==========================================
echo  [1/6] Reading current version...

set "CURRENT_VERSION="
for /f "tokens=3 delims= " %%a in ('findstr /C:"#define MyAppVersion" installer.iss 2^>nul') do (
    set "CURRENT_VERSION=%%~a"
)

if "%CURRENT_VERSION%"=="" set "CURRENT_VERSION=8.0"
echo       Current version: %CURRENT_VERSION%
echo.

REM ==========================================
REM  Ask for new version
REM ==========================================
echo  [2/6] Version selection:
set /p NEW_VERSION="       New version (Enter to auto-bump, or type like 8.1): "

if "%NEW_VERSION%"=="" (
    for /f "tokens=1,2 delims=." %%a in ("%CURRENT_VERSION%") do (
        set "MAJOR=%%a"
        set "MINOR=%%b"
    )
    if "!MINOR!"=="" set "MINOR=0"
    set /a "MINOR=!MINOR! + 1"
    set "NEW_VERSION=!MAJOR!.!MINOR!"
    echo       Auto-bumped to: !NEW_VERSION!
)
echo.

REM ==========================================
REM  Kill running AETHER
REM ==========================================
echo  [3/6] Stopping running AETHER instances...
taskkill /F /IM "AETHER.exe" >nul 2>&1
taskkill /F /IM "pythonw.exe" /FI "WINDOWTITLE eq AETHER*" >nul 2>&1
timeout /t 1 /nobreak >nul
echo       Done.
echo.

REM ==========================================
REM  Clean old build files
REM ==========================================
echo  [4/6] Cleaning old build files...

if exist "AETHER_Portable.zip" del /q "AETHER_Portable.zip" 2>nul
if exist "portable_build" (
    rmdir /s /q "portable_build" 2>nul
    if exist "portable_build" (
        timeout /t 2 /nobreak >nul
        rmdir /s /q "portable_build" 2>nul
    )
)
if exist "installer_output" rmdir /s /q "installer_output" 2>nul
if exist "test_extract" rmdir /s /q "test_extract" 2>nul

echo       Cleaned!
echo.

REM ==========================================
REM  Run package.py
REM ==========================================
echo  [5/6] Building portable package (5-10 min)...
echo       This downloads Python + installs all packages.
echo.

python package.py
if errorlevel 1 (
    echo.
    echo  [X] Packaging failed!
    pause
    exit /b 1
)

if not exist "portable_build\AETHER.bat" (
    echo  [X] portable_build not created properly!
    pause
    exit /b 1
)

echo.
echo       [OK] Portable build complete.
echo.

REM ==========================================
REM  Update version in installer.iss
REM ==========================================
echo  [6/6] Updating installer.iss version and compiling...

if not "%NEW_VERSION%"=="%CURRENT_VERSION%" (
    powershell -Command "(Get-Content installer.iss) -replace '#define MyAppVersion \"%CURRENT_VERSION%\"', '#define MyAppVersion \"%NEW_VERSION%\"' | Set-Content installer.iss"
    echo       Version bumped: %CURRENT_VERSION% -^> %NEW_VERSION%
)
echo.

REM ==========================================
REM  Compile installer
REM ==========================================
echo       Compiling installer (2-3 min)...
echo.

"%INNO_PATH%" installer.iss
if errorlevel 1 (
    echo.
    echo  [X] Inno Setup compilation failed!
    pause
    exit /b 1
)

echo.
echo  ============================================================
echo                       BUILD COMPLETE!
echo  ============================================================
echo.

set "OUTPUT_FILE=installer_output\AETHER_Setup_v%NEW_VERSION%.exe"
if exist "%OUTPUT_FILE%" (
    for %%I in ("%OUTPUT_FILE%") do (
        set "SIZE=%%~zI"
        set /a "SIZE_MB=!SIZE! / 1048576"
        echo    Installer: %OUTPUT_FILE%
        echo    Size: !SIZE_MB! MB
    )
) else (
    echo    Installer: installer_output\
)

echo.
echo    Files ready for sharing:
echo      1. installer_output\AETHER_Setup_v%NEW_VERSION%.exe  (installer)
echo      2. AETHER_Portable.zip                                (portable zip)
echo.
echo  ============================================================
echo.

REM ==========================================
REM  Ask to open folder + test install
REM ==========================================
set /p ACTION="  Open installer folder? (Y/n): "
if /i not "%ACTION%"=="n" (
    explorer installer_output
)

echo.
set /p TEST="  Install AETHER now to test? (Y/n): "
if /i not "%TEST%"=="n" (
    start "" "%OUTPUT_FILE%"
)

echo.
echo  Done! Press any key to exit.
pause >nul
exit /b 0