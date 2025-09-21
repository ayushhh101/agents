@echo off
echo ======================================================
echo MongoDB API Server Setup - Hackathon Helper
echo ======================================================
echo.

echo 1. Activating virtual environment...
call nourish-app-env\Scripts\activate.bat

echo.
echo 2. Installing required packages...
pip install fastapi uvicorn[standard] pymongo motor python-dotenv pydantic certifi dnspython

echo.
echo 3. Starting server...
echo.
echo Server will be available at:
echo - http://localhost:8000/docs (API documentation)
echo - http://localhost:8000/api/meal-plan/mongodb (MongoDB endpoint)
echo.
echo You can test with the following JSON payload:
echo {
echo   "user": {
echo     "userId": "demo_user_123",
echo     "preferences": {
echo       "dietary": ["vegetarian"],
echo       "cuisines": ["South Indian", "Gujarati"],
echo       "allergies": ["dairy"],
echo       "healthGoals": ["muscle-building"],
echo       "maxCalories": 2200,
echo       "minProtein": 90,
echo       "maxCarbs": 200,
echo       "maxFats": 75,
echo       "dailyBudget": 300
echo     }
echo   }
echo }
echo.
echo Starting server now...
echo.
python start_api.py

echo.
echo If the server fails to start, press any key to exit
pause