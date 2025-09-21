#!/usr/bin/env python3
"""
Test script to validate cuisine preference handling in the meal optimizer agent
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Mock the missing modules for testing
class MockDuckDB:
    def connect(self, *args, **kwargs):
        return self
    def execute(self, *args, **kwargs):
        return self
    def fetchall(self):
        return []

class MockPyMongo:
    class MongoClient:
        def __init__(self, *args, **kwargs):
            pass

# Add mocks to sys.modules
sys.modules['duckdb'] = MockDuckDB()
sys.modules['pymongo'] = MockPyMongo()
sys.modules['pymongo.MongoClient'] = MockPyMongo.MongoClient
sys.modules['motor'] = type('Motor', (), {'motor_asyncio': type('MotorAsyncio', (), {'AsyncIOMotorClient': MockPyMongo.MongoClient})})()

try:
    # Now import the meal optimizer agent
    from agents.meal_optimizer_agent import get_budget_filtered_recipes_flexible
    
    print("✅ Successfully imported meal optimizer agent")
    
    # Test the cuisine preference logic
    print("\n🧪 Testing cuisine preference handling...")
    
    # Mock the recipe search function
    def mock_recipes_search_flexible(*args, **kwargs):
        cuisines = kwargs.get('cuisines', [])
        
        # Create mock recipes with different cuisines
        mock_recipes = [
            {"recipe_name": "Masala Dosa", "cuisine": "South Indian", "cost_estimate": 40, "calories": 300, "protein": 12},
            {"recipe_name": "Dhokla", "cuisine": "Gujarati", "cost_estimate": 35, "calories": 200, "protein": 8},
            {"recipe_name": "Butter Chicken", "cuisine": "Punjabi", "cost_estimate": 80, "calories": 400, "protein": 25},
            {"recipe_name": "Pav Bhaji", "cuisine": "Maharashtrian", "cost_estimate": 50, "calories": 350, "protein": 10},
            {"recipe_name": "Sambar Rice", "cuisine": "South Indian", "cost_estimate": 45, "calories": 320, "protein": 14},
            {"recipe_name": "Gujarati Thali", "cuisine": "Gujarati", "cost_estimate": 60, "calories": 450, "protein": 18}
        ]
        
        # Filter by requested cuisines
        if cuisines:
            filtered_recipes = []
            for recipe in mock_recipes:
                for cuisine in cuisines:
                    if cuisine.lower() in recipe['cuisine'].lower():
                        filtered_recipes.append(recipe)
                        break
            return filtered_recipes
        
        return mock_recipes
    
    # Replace the actual function with our mock
    import tools.recipes_tool
    tools.recipes_tool.recipes_search_flexible = mock_recipes_search_flexible
    
    # Test case 1: South Indian and Gujarati preferences
    print("\n📋 Test 1: South Indian and Gujarati cuisines")
    result = get_budget_filtered_recipes_flexible(
        dietary=["vegetarian"],
        allergies=[],
        cuisines=["South Indian", "Gujarati"],
        max_budget=100.0
    )
    
    print(f"Found {len(result)} recipes:")
    for recipe in result:
        print(f"  - {recipe['recipe_name']} ({recipe['cuisine']}) - ₹{recipe['cost_estimate']}")
    
    # Check if South Indian and Gujarati dishes are prioritized
    south_indian_count = sum(1 for r in result if "South Indian" in r.get('cuisine', ''))
    gujarati_count = sum(1 for r in result if "Gujarati" in r.get('cuisine', ''))
    other_count = len(result) - south_indian_count - gujarati_count
    
    print(f"\n📊 Cuisine distribution:")
    print(f"  South Indian: {south_indian_count}")
    print(f"  Gujarati: {gujarati_count}")
    print(f"  Others: {other_count}")
    
    if south_indian_count > 0 and gujarati_count > 0:
        print("✅ SUCCESS: Both preferred cuisines found in results")
    else:
        print("❌ ISSUE: Preferred cuisines not properly prioritized")
    
    print("\n" + "="*50)
    print("✅ Cuisine preference test completed!")
    
except Exception as e:
    print(f"❌ Error during testing: {str(e)}")
    import traceback
    traceback.print_exc()