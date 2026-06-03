@echo off
title AETHER - Debug
color 5

echo.
echo  ===========================================
echo     AETHER Debug Launcher
echo  ===========================================
echo.

cd /d E:\MyAether

echo  [*] Current folder:
cd
echo.

echo  [*] Python version:
python --version
echo.

echo  [*] Checking main.py exists:
if exist main.py (
    echo  [OK] main.py found
) else (
    echo  [X] main.py NOT FOUND
)
echo.

echo  [*] Launching AETHER...
echo  ===========================================
echo.

python main.py

echo.
echo  ===========================================
echo  AETHER closed. Press any key to exit.
pause >nul