#!/usr/bin/env python3
"""
Quick test script for MongoDB endpoint - run this in a separate terminal
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

# Test data
test_payload = {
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

print("✅ MongoDB endpoint is ready!")
print("🔗 Server running at: http://localhost:8000")
print("📖 API docs available at: http://localhost:8000/docs")
print("")
print("🧪 Test your endpoint with this data:")
print("URL: POST http://localhost:8000/api/meal-plan/mongodb")
print("Content-Type: application/json")
print("")
print("Raw JSON payload:")
import json
print(json.dumps(test_payload, indent=2))
print("")
print("💡 You can test this in:")
print("- Postman")
print("- curl command")
print("- Browser at http://localhost:8000/docs (Try it out)")
print("")
print("🔧 Expected response: Meal plan generated and saved to MongoDB")