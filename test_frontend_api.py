# test_frontend_api.py - UPDATED FOR NEW API STRUCTURE
"""
Comprehensive test script for the meal planner API
Tests all endpoints with realistic data
"""

import requests
import json
import time
from typing import Dict, Any

# API Configuration
API_BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health endpoint"""
    print("🔍 Testing Health Check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API is healthy - Version: {data.get('version')}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        print("💡 Make sure the API is running: python start_api.py")
        return False

def test_frontend_direct_request():
    """Test the frontend direct request - YOUR MAIN USE CASE"""
    print("\n🎯 Testing Frontend Direct Request (Your Use Case)...")
    
    # Your exact format
    request_data = {
        "user": {
            "userId": "demo_user_123",
            "preferences": {
                "dietary": ["vegetarian"],
                "cuisines": ["North Indian", "Gujarati"],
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
    
    print(f"� Sending to: {API_BASE_URL}/api/meal-plan/frontend")
    print(f"📤 Request Data:")
    print(json.dumps(request_data, indent=2))
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/api/meal-plan/frontend",
            json=request_data,
            headers={"Content-Type": "application/json"},
            timeout=60  # AI generation can take time
        )
        end_time = time.time()
        
        print(f"📬 Response Status: {response.status_code}")
        print(f"⏱️ Response Time: {end_time - start_time:.2f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get("success"):
                print("✅ SUCCESS! Meal plan generated successfully!")
                
                # Extract and display key information
                data = result.get("data", {})
                meal_plan = data.get("mealPlan", {})
                
                print(f"\n📋 Plan Summary:")
                print(f"   👤 User ID: {data.get('userId')}")
                print(f"   🆔 Plan ID: {data.get('planId')}")
                print(f"   📅 Days in plan: {len(meal_plan.get('days', []))}")
                
                if meal_plan:
                    print(f"   🔥 Daily Calories: {meal_plan.get('actual_daily_calories', 0):.0f}")
                    print(f"   💪 Daily Protein: {meal_plan.get('actual_daily_protein', 0):.0f}g")
                    print(f"   💰 Daily Cost: ₹{meal_plan.get('estimated_daily_cost', 0):.0f}")
                    
                    # Show constraints compliance
                    constraints = meal_plan.get('constraints_met', {})
                    print(f"\n🎯 Constraints Met:")
                    print(f"   Calories: {'✅' if constraints.get('calories') else '❌'}")
                    print(f"   Protein: {'✅' if constraints.get('protein') else '❌'}")
                    print(f"   Budget: {'✅' if constraints.get('budget') else '❌'}")
                    
                    # Show first meal as example
                    days = meal_plan.get("days", [])
                    if days and days[0].get("meals"):
                        first_meal = days[0]["meals"][0]
                        recipe = first_meal.get("selected_recipe", {})
                        print(f"\n🍳 Example Meal ({first_meal.get('meal_type', 'Unknown')}):")
                        print(f"   📛 Name: {recipe.get('name', 'N/A')}")
                        print(f"   🌶️ Cuisine: {recipe.get('cuisine', 'N/A')}")
                        print(f"   🔥 Calories: {recipe.get('calories', 0):.0f}")
                        print(f"   ⏱️ Prep time: {recipe.get('prep_time', 0)} min")
                        print(f"   💰 Cost: ₹{recipe.get('cost_estimate', 0):.0f}")
                
                return True
            else:
                print(f"❌ Error in response: {result.get('error', 'Unknown error')}")
                print(f"📝 Message: {result.get('message', 'No message')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            try:
                error_data = response.json()
                print(f"📝 Error Details: {json.dumps(error_data, indent=2)}")
            except:
                print(f"📝 Raw Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout (>60s). The AI might be processing or API is slow.")
        return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_budget_scenarios():
    """Test different budget scenarios"""
    print("\n💰 Testing Different Budget Scenarios...")
    
    scenarios = [
        {
            "name": "Budget-Friendly",
            "data": {
                "user": {
                    "userId": "budget_user",
                    "preferences": {
                        "dietary": ["vegetarian"],
                        "cuisines": ["Gujarati"],
                        "allergies": [],
                        "healthGoals": ["weight-loss"],
                        "maxCalories": 1600,
                        "minProtein": 60,
                        "maxCarbs": 180,
                        "maxFats": 50,
                        "dailyBudget": 120
                    }
                }
            }
        },
        {
            "name": "Premium",
            "data": {
                "user": {
                    "userId": "premium_user",
                    "preferences": {
                        "dietary": ["vegetarian"],
                        "cuisines": ["North Indian", "Punjabi"],
                        "allergies": [],
                        "healthGoals": ["muscle-building"],
                        "maxCalories": 2800,
                        "minProtein": 140,
                        "maxCarbs": 350,
                        "maxFats": 100,
                        "dailyBudget": 450
                    }
                }
            }
        }
    ]
    
    for scenario in scenarios:
        print(f"\n🧪 Testing {scenario['name']} Scenario...")
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/meal-plan/frontend",
                json=scenario["data"],
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    meal_plan = result.get("data", {}).get("mealPlan", {})
                    cost = meal_plan.get('estimated_daily_cost', 0)
                    calories = meal_plan.get('actual_daily_calories', 0)
                    print(f"   ✅ {scenario['name']}: ₹{cost:.0f}/day, {calories:.0f} kcal")
                else:
                    print(f"   ❌ {scenario['name']}: {result.get('error', 'Failed')}")
            else:
                print(f"   ❌ {scenario['name']}: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ {scenario['name']}: {e}")

def test_dataset_stats():
    """Test dataset statistics endpoint"""
    print("\n📊 Testing Dataset Statistics...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/dataset/stats", timeout=10)
        if response.status_code == 200:
            stats = response.json()
            print("✅ Dataset Statistics Retrieved:")
            print(f"   📈 Total Recipes: {stats.get('total_recipes', 'N/A')}")
            print(f"   🏪 Total Cuisines: {stats.get('total_cuisines', 'N/A')}")
            return True
        else:
            print(f"❌ Failed to get stats: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Stats request failed: {e}")
        return False

def test_recipe_search():
    """Test recipe search endpoint"""
    print("\n🔍 Testing Recipe Search...")
    search_data = {
        "dietary": ["vegetarian"],
        "cuisines": ["North Indian"],
        "allergies": [],
        "maxBudget": 150,
        "limit": 5
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/recipes/search",
            json=search_data,
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            recipes = result.get("recipes", [])
            print(f"✅ Found {len(recipes)} recipes matching criteria")
            if recipes:
                first_recipe = recipes[0]
                print(f"   🍽️ Example: {first_recipe.get('recipe_name', 'Unknown')}")
                print(f"   💰 Cost: ₹{first_recipe.get('cost_estimate', 0)}")
            return True
        else:
            print(f"❌ Recipe search failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Recipe search error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Comprehensive Meal Planner API Testing")
    print("=" * 60)
    
    # Test 1: Health Check
    if not test_health_check():
        print("\n❌ API is not accessible. Please check:")
        print("   1. Run: python start_api.py")
        print("   2. Check if port 8000 is free")
        print("   3. Verify .env file has GEMINI_API_KEY")
        return
    
    # Test 2: Main Use Case - Frontend Direct
    success = test_frontend_direct_request()
    
    # Test 3: Budget Scenarios (if main test worked)
    if success:
        test_budget_scenarios()
    
    # Test 4: Additional Endpoints
    test_dataset_stats()
    test_recipe_search()
    
    print(f"\n🎯 Testing Complete!")
    print("\n💡 Next Steps for Frontend Integration:")
    print("   1. Use the '/api/meal-plan/frontend' endpoint")
    print("   2. Send your exact JSON format (tested above)")
    print("   3. Handle the response structure shown")
    print("   4. Implement error handling for timeout/failures")
    print("   5. Consider caching responses for better UX")
    
    print(f"\n📚 API Documentation: http://localhost:8000/docs")

if __name__ == "__main__":
    main()