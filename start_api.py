# start_api.py
"""
Startup script for the Meal Planner API
"""

import os
import sys
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """Start the API server"""
    
    print("🚀 Starting Meal Planner API...")
    print("=" * 50)
    
    # Check required environment variables
    required_vars = ["GEMINI_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Please set these in your .env file")
        return
    
    # Optional environment variables
    mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    db_name = os.getenv("MONGO_DB_NAME", "meal_planner")
    
    print("📋 Configuration:")
    print(f"   MongoDB URL: {mongo_url}")
    print(f"   Database: {db_name}")
    print(f"   Gemini Model: {os.getenv('GEMINI_MODEL', 'gemini-2.0-flash')}")
    
    print("\n🌐 API Endpoints:")
    print("   Health Check: http://localhost:8000/health")
    print("   Frontend API: http://localhost:8000/api/meal-plan/frontend")
    print("   User API: http://localhost:8000/api/meal-plan/user")
    print("   MongoDB API: http://localhost:8000/api/meal-plan/mongodb")
    print("   Documentation: http://localhost:8000/docs")
    
    print("\n🔧 Starting server...")
    
    # Start the server
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()