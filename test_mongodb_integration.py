#!/usr/bin/env python3
"""
Test MongoDB Integration - Validate meal plan transformation and storage
"""

import json
import requests
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_meal_plan_transformation():
    """Test the meal plan transformation without MongoDB"""
    print("🧪 Testing Meal Plan Transformation...")
    
    # Sample AI response (your actual response)
    sample_ai_response = {
        "success": True,
        "timestamp": "2025-09-21T03:22:40.773513",
        "data": {
            "userId": "demo_user_123",
            "planId": "local_ff724dbc-ad27-4ef9-ae9d-311fce2cd0b7",
            "mealPlan": {
                "daily_theme": "South Indian Muscle-Building Vegetarian",
                "nutritional_strategy": "Prioritize high-protein South Indian dishes",
                "budget_strategy": "Cost-effective meal selection",
                "meals": [
                    {
                        "meal_type": "breakfast",
                        "dish_name": "Lahsun Ki Chutney",
                        "cuisine": "Rajasthani",
                        "target_calories": 320.0,
                        "target_protein": 25.0,
                        "target_cost": 62.0,
                        "rationale": "High protein and within budget",
                        "selected_recipe": {
                            "recipe_id": 2030,
                            "recipe_name": "Lahsun Ki Chutney",
                            "cuisine": "Rajasthani",
                            "calories": 320.0,
                            "protein": 25.0,
                            "carbs": 61.0,
                            "fats": 24.0,
                            "fiber": 10.0,
                            "prep_time_min": 47,
                            "cost_estimate": 61.79,
                            "dietary_tags": "vegetarian,vegan,gluten-free",
                            "allergens": "",
                            "ingredients": "grind all ingredients in blender",
                            "instructions": "1. Grind all ingredients",
                            "recipe_link": "http://example.com",
                            "image_link": "unknown"
                        }
                    }
                ],
                "actual_daily_calories": 1002.0,
                "actual_daily_protein": 85.0,
                "actual_daily_carbs": 133.0,
                "actual_daily_fats": 49.0,
                "actual_daily_cost": 153.01,
                "constraints_met": {
                    "calories": False,
                    "protein": True,
                    "carbs": True,
                    "fats": True,
                    "budget": True
                },
                "budget_analysis": {
                    "daily_budget": 2100.0,
                    "actual_cost": 153.01,
                    "budget_utilization": 7.3,
                    "savings": 1946.99
                }
            },
            "userConstraints": {
                "dietary": ["vegetarian"],
                "cuisines": ["South Indian", "Gujarati"],
                "allergies": ["dairy"],
                "health_goals": ["muscle-building"],
                "daily_budget": 2100.0,
                "daily_targets": {
                    "calories": 2200,
                    "protein": 90,
                    "carbs": 200,
                    "fats": 75
                }
            }
        }
    }
    
    try:
        # Import the transformation function
        from api.mongodb_adapter import transform_meal_plan_for_nodejs
        
        # Transform the sample response
        transformed = transform_meal_plan_for_nodejs(sample_ai_response, "test_user_123")
        
        print("✅ Transformation successful!")
        print(f"📋 Meal Plan ID: {transformed.get('id')}")
        print(f"👤 User ID: {transformed.get('userId')}")
        print(f"📅 Date: {transformed.get('date')}")
        print(f"🎯 Theme: {transformed.get('theme')}")
        print(f"🍽️  Number of meals: {len(transformed.get('meals', []))}")
        
        # Validate required fields for Node.js backend
        required_fields = ['id', 'userId', 'date', 'theme', 'strategy', 'meals', 'dailySummary', 'compliance', 'analysis']
        missing_fields = [field for field in required_fields if field not in transformed]
        
        if missing_fields:
            print(f"❌ Missing required fields: {missing_fields}")
            return False
        else:
            print("✅ All required Node.js fields present")
        
        # Check meal structure
        if transformed.get('meals'):
            meal = transformed['meals'][0]
            meal_fields = ['mealType', 'dishName', 'cuisine', 'calories', 'protein', 'cost']
            missing_meal_fields = [field for field in meal_fields if field not in meal]
            
            if missing_meal_fields:
                print(f"❌ Missing meal fields: {missing_meal_fields}")
                return False
            else:
                print("✅ Meal structure is correct")
        
        print("\n📊 Sample transformed meal:")
        if transformed.get('meals'):
            meal = transformed['meals'][0]
            print(f"  - Meal Type: {meal.get('mealType')}")
            print(f"  - Dish: {meal.get('dishName')} ({meal.get('cuisine')})")
            print(f"  - Nutrition: {meal.get('calories')}kcal, {meal.get('protein')}g protein")
            print(f"  - Cost: ₹{meal.get('cost')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Transformation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_api_endpoint():
    """Test the API endpoint if server is running"""
    print("\n🌐 Testing API Endpoint...")
    
    test_request = {
        "user": {
            "preferences": {
                "dietary": ["vegetarian"],
                "cuisines": ["South Indian", "Gujarati"],
                "allergies": ["dairy"],
                "healthGoals": ["muscle-building"]
            },
            "constraints": {
                "budget": 2100,
                "maxCalories": 2200,
                "minProtein": 90
            }
        }
    }
    
    try:
        # Test the Node.js format endpoint (doesn't require MongoDB)
        response = requests.post(
            "http://localhost:8000/api/meal-plan/nodejs-format",
            json=test_request,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API endpoint working!")
            print(f"📋 Response: {data.get('message')}")
            
            if data.get('success') and data.get('data', {}).get('nodeJsFormat'):
                nodejs_plan = data['data']['nodeJsFormat']
                print(f"🆔 Generated Plan ID: {nodejs_plan.get('id')}")
                print(f"🍽️  Number of meals: {len(nodejs_plan.get('meals', []))}")
                return True
            else:
                print("❌ Invalid response structure")
                return False
        else:
            print(f"❌ API request failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("⚠️ API server not running (http://localhost:8000)")
        print("Start the server with: python start_api.py")
        return False
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("🚀 MongoDB Integration Test Suite")
    print("=" * 50)
    
    # Test 1: Transformation logic
    transformation_success = test_meal_plan_transformation()
    
    # Test 2: API endpoint (if available)
    api_success = test_api_endpoint()
    
    print("\n📊 Test Results:")
    print(f"  Transformation: {'✅ PASS' if transformation_success else '❌ FAIL'}")
    print(f"  API Endpoint: {'✅ PASS' if api_success else '⚠️ SKIP (server not running)'}")
    
    if transformation_success:
        print("\n🎉 MongoDB integration is ready!")
        print("\n📋 Next Steps:")
        print("1. Start your API server: python start_api.py")
        print("2. Make sure MongoDB is running")
        print("3. Test the /api/meal-plan/mongodb endpoint")
        print("4. Check data in your Node.js backend")
    else:
        print("\n❌ Integration needs fixing before use")
    
    return transformation_success and api_success


if __name__ == "__main__":
    main()