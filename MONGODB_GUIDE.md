# Hackathon MongoDB Integration Guide

## 🚨 Issue: "ModuleNotFoundError: No module named 'fastapi'"

This happens because your Python interpreter isn't finding the FastAPI package. There are two possible scenarios:

### Option 1: Virtual Environment Issue
You need to activate your virtual environment before running the server:

```bash
# First activate your virtual environment
.\nourish-app-env\Scripts\activate

# Then run the server
python start_api.py
```

### Option 2: Missing Package
FastAPI might not be installed in your virtual environment:

```bash
# First activate your virtual environment
.\nourish-app-env\Scripts\activate

# Install FastAPI and related packages
pip install fastapi uvicorn[standard] pymongo motor python-dotenv pydantic
```

## 🚀 Quick Fix: Use our batch files

I've created two batch files to make this easier:

1. **setup_and_run.bat** - Activates virtual env, installs packages, and runs server
2. **run_simple.bat** - Simplified version that just activates and runs a more reliable server

Double-click either batch file to start the server quickly.

## 📋 Testing Your MongoDB Endpoint

Once the server is running, test your endpoint with this payload:

**URL:** `POST http://localhost:8000/api/meal-plan/mongodb`

**Headers:** 
- Content-Type: application/json

**Body:**
```json
{
  "user": {
    "userId": "demo_user_123",
    "preferences": {
      "dietary": ["vegetarian"],
      "cuisines": ["South Indian", "Gujarati"],
      "allergies": ["dairy"],
      "healthGoals": ["muscle-building"],
      "maxCalories": 2200,
      "minProtein": 90,
      "maxCarbs": 200,
      "maxFats": 75,
      "dailyBudget": 300
    }
  }
}
```

## 🔍 Test Your MongoDB Connection

Your MongoDB connection is already working:
- MongoDB URL: `mongodb+srv://ayushsawant28112005:ayush2811@cluster0.mfpxox0.mongodb.net/?retryWrites=true&w=majority`
- Database name: `meal_planner`

If you want to test the connection separately:

```bash
# Activate your virtual environment
.\nourish-app-env\Scripts\activate

# Run the MongoDB test script
python test_mongodb.py
```

## 📚 API Documentation

When the server is running, visit:
- http://localhost:8000/docs

This shows all available endpoints with interactive testing capabilities.

Good luck with your hackathon! 🚀