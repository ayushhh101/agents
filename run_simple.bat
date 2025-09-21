@echo off
echo ======================================================
echo MongoDB API Server - Simple Mode
echo ======================================================
echo.

echo 1. Activating virtual environment...
call nourish-app-env\Scripts\activate.bat

echo.
echo 2. Starting simple server (without reload)...
python run_simple.py

echo.
echo If the server fails to start, press any key to exit
pause