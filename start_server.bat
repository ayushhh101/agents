@echo off
echo Activating virtual environment...
call .\nourish-app-env\Scripts\activate.bat

echo Starting FastAPI server...
python start_api.py

pause