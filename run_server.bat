@echo off
echo Starting MongoDB API Server...
echo ==========================
echo.
echo 1. Activating virtual environment...
call nourish-app-env\Scripts\activate.bat

echo.
echo 2. Starting server...
python start_api.py
pause