# ai-agent-service/api/services.py
import sys
import os
from datetime import datetime
import uuid
from typing import Dict, Any, List, Optional
# Note: MongoDB packages (pymongo, motor) should be installed separately
# pip install pymongo motor

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.meal_optimizer_agent import meal_optimizer_agent
from tools.recipes_tool import recipes_search_flexible, get_dataset_stats
from api.models import (
    MealPlanRequest, MealPlanResponse, RecipeSearchRequest, 
    UserBasedMealRequest, FrontendMealRequest, MongoUser, 
    UserPreferences, MealPlanHistory
)

class MongoDBService:
    """MongoDB service for user data and meal plan history"""
    
    def __init__(self):
        # MongoDB connection string - adjust as needed
        self.mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        self.db_name = os.getenv("MONGO_DB_NAME", "meal_planner")
        self.client = None
        self.db = None
        
        # Try to import MongoDB packages
        try:
            import pymongo
            from pymongo import MongoClient
            self.pymongo = pymongo
            self.MongoClient = MongoClient
            self.available = True
        except ImportError:
            print("Warning: pymongo not installed. MongoDB features disabled.")
            self.available = False
    
    def connect(self):
        """Connect to MongoDB"""
        if not self.available:
            return False
            
        try:
            self.client = self.MongoClient(self.mongo_url)
            self.db = self.client[self.db_name]
            return True
        except Exception as e:
            print(f"MongoDB connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Fetch user by ID from MongoDB"""
        if not self.available or not self.connect():
            return None
            
        try:
            user_data = self.db.users.find_one({"userId": user_id})
            return user_data
        except Exception as e:
            print(f"Error fetching user: {e}")
            return None
    
    def save_meal_plan(self, user_id: str, meal_plan: Dict[str, Any], preferences: Dict[str, Any]) -> str:
        """Save meal plan to MongoDB"""
        if not self.available or not self.connect():
            return "local_" + str(uuid.uuid4())
            
        try:
            plan_id = str(uuid.uuid4())
            meal_plan_doc = {
                "userId": user_id,
                "planId": plan_id,
                "mealPlan": meal_plan,
                "preferences": preferences,
                "createdAt": datetime.now()
            }
            
            self.db.meal_plans.insert_one(meal_plan_doc)
            return plan_id
        except Exception as e:
            print(f"Error saving meal plan: {e}")
            return "error_" + str(uuid.uuid4())

def format_mongodb_response(result: Dict[str, Any], user_id: str) -> Dict[str, Any]:
    """Format response for MongoDB storage and frontend consumption"""
    
    if not result.get("success"):
        return {
            "success": False,
            "error": result.get("error", "Unknown error"),
            "message": result.get("message", "Failed to generate meal plan"),
            "timestamp": datetime.now().isoformat(),
            "data": None
        }
    
    meal_plan = result["meal_plan"]
    
    # Format meals for MongoDB
    formatted_meals = []
    for meal in meal_plan.get("meals", []):
        recipe = meal.get("selected_recipe", {})
        
        # Clean and format instructions
        instructions = recipe.get("instructions", "")
        if instructions and len(instructions) > 20:
            instruction_steps = [step.strip() for step in instructions.split('\n') if step.strip()]
        else:
            instruction_steps = ["Traditional preparation method"]
        
        # Format ingredients as array
        ingredients_raw = recipe.get("ingredients", "")
        ingredients_array = []
        if ingredients_raw:
            # Split by comma and clean
            ingredients_array = [ing.strip() for ing in ingredients_raw.split(',') if ing.strip()]
        
        formatted_meal = {
            "mealType": meal.get("meal_type", "lunch"),
            "recipe": {
                "id": recipe.get("recipe_id", 0),
                "name": recipe.get("recipe_name", "Unknown Recipe"),
                "cuisine": recipe.get("cuisine", "Indian"),
                "prepTime": recipe.get("prep_time_min", 30),
                "servings": 2,
                "difficulty": "Medium",
                "nutrition": {
                    "calories": recipe.get("calories", 300),
                    "protein": recipe.get("protein", 12),
                    "carbs": recipe.get("carbs", 35),
                    "fats": recipe.get("fats", 10),
                    "fiber": recipe.get("fiber", 4),
                    "sugar": recipe.get("sugar", 6)
                },
                "cost": {
                    "total": recipe.get("cost_estimate", 50),
                    "perServing": round(recipe.get("cost_estimate", 50) / 2, 2),
                    "budgetFriendly": recipe.get("budget_friendly", True),
                    "valueScore": recipe.get("value_for_money", 1.0)
                },
                "ingredients": ingredients_array,
                "instructions": instruction_steps,
                "dietaryTags": recipe.get("dietary_tags", "vegetarian").split(",") if recipe.get("dietary_tags") else ["vegetarian"],
                "allergens": recipe.get("allergens", "").split(",") if recipe.get("allergens") else [],
                "links": {
                    "recipe": recipe.get("recipe_link", ""),
                    "image": recipe.get("image_link", "")
                },
                "source": {
                    "database": recipe.get("from_user_database", False),
                    "nutritionSource": recipe.get("nutrition_source", "estimated"),
                    "matchScore": recipe.get("match_score", 0)
                }
            },
            "rationale": meal.get("rationale", "Selected for balanced nutrition and budget fit"),
            "targetNutrition": {
                "calories": meal.get("target_calories", 500),
                "protein": meal.get("target_protein", 15),
                "budget": meal.get("target_cost", 50)
            }
        }
        formatted_meals.append(formatted_meal)
    
    # Format budget analysis
    budget_analysis = meal_plan.get("budget_analysis", {})
    db_analysis = meal_plan.get("database_analysis", {})
    
    # Calculate totals
    total_prep_time = sum(meal["recipe"]["prepTime"] for meal in formatted_meals)
    total_fiber = sum(meal["recipe"]["nutrition"]["fiber"] for meal in formatted_meals)
    
    # Create MongoDB-compatible response
    mongodb_response = {
        "success": True,
        "timestamp": datetime.now().isoformat(),
        "data": {
            "mealPlan": {
                "id": str(uuid.uuid4()),
                "userId": user_id,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "theme": meal_plan.get("daily_theme", "Balanced Indian Cuisine"),
                "strategy": {
                    "nutritional": meal_plan.get("nutritional_strategy", "Balanced nutrition"),
                    "budget": meal_plan.get("budget_strategy", "Cost-effective meal selection")
                },
                "meals": formatted_meals,
                "dailySummary": {
                    "nutrition": {
                        "calories": meal_plan.get("actual_daily_calories", 0),
                        "protein": meal_plan.get("actual_daily_protein", 0),
                        "carbs": meal_plan.get("actual_daily_carbs", 0),
                        "fats": meal_plan.get("actual_daily_fats", 0),
                        "fiber": total_fiber,
                        "sugar": sum(meal["recipe"]["nutrition"]["sugar"] for meal in formatted_meals)
                    },
                    "budget": {
                        "planned": budget_analysis.get("daily_budget", 200),
                        "actual": budget_analysis.get("actual_cost", 0),
                        "savings": budget_analysis.get("savings", 0),
                        "utilization": budget_analysis.get("budget_utilization", 0),
                        "efficiency": budget_analysis.get("budget_efficiency", "Good"),
                        "costPerCalorie": budget_analysis.get("cost_per_calorie", 0),
                        "costPerProtein": budget_analysis.get("cost_per_protein", 0)
                    },
                    "timing": {
                        "totalPrepTime": total_prep_time,
                        "averagePrepTime": round(total_prep_time / len(formatted_meals), 1) if formatted_meals else 0
                    }
                },
                "compliance": {
                    "nutritionTargets": meal_plan.get("constraints_met", {}),
                    "dietaryRestrictions": True,
                    "allergenFree": len(budget_analysis.get("constraint_warnings", [])) == 0,
                    "budgetCompliant": meal_plan.get("constraints_met", {}).get("budget", True)
                },
                "analysis": {
                    "database": {
                        "recipesAnalyzed": db_analysis.get("total_available_recipes", 0),
                        "matchSuccessRate": db_analysis.get("match_success_rate", 0),
                        "uniqueRecipes": db_analysis.get("unique_recipes_used", 0),
                        "utilization": db_analysis.get("database_utilization", "Good")
                    },
                    "cuisineDistribution": meal_plan.get("cuisine_distribution", {}),
                    "warnings": budget_analysis.get("constraint_warnings", [])
                }
            },
            "userConstraints": result["user_constraints"],
            "processingInfo": result.get("processing_info", {})
        },
        "metadata": {
            "version": "2.0",
            "features": ["budget-aware", "nutrition-optimized", "allergy-safe", "database-driven"],
            "generatedAt": datetime.now().isoformat(),
            "processingTime": result.get("processing_time", 0)
        }
    }
    
    return mongodb_response

class MealPlanService:
    """Enhanced service for meal planning with MongoDB integration"""
    
    def __init__(self):
        self.model_name = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
        self.mongo_service = MongoDBService()
    
    def generate_meal_plan_for_user(self, request: UserBasedMealRequest) -> MealPlanResponse:
        """Generate meal plan using user ID to fetch preferences from MongoDB"""
        try:
            # Fetch user from MongoDB
            user_data = self.mongo_service.get_user_by_id(request.userId)
            if not user_data:
                return MealPlanResponse(
                    success=False,
                    timestamp=datetime.now().isoformat(),
                    error=f"User {request.userId} not found in database",
                    message="Please ensure user exists in the system"
                )
            
            # Extract preferences from user data
            preferences_data = user_data.get("preferences", {})
            
            # Prepare state for meal optimizer agent
            state = {
                "preferences": preferences_data,
                "budget": request.customBudget or (preferences_data.get("dailyBudget", 200) * 7)  # Weekly budget
            }
            
            # Generate meal plan using the agent
            result = meal_optimizer_agent(state, request.message)
            
            if result.get("success"):
                # Save to MongoDB
                plan_id = self.mongo_service.save_meal_plan(
                    request.userId, 
                    result["meal_plan"], 
                    preferences_data
                )
                result["planId"] = plan_id
            
            return self._format_response(result, request.userId)
            
        except Exception as e:
            return MealPlanResponse(
                success=False,
                timestamp=datetime.now().isoformat(),
                error=str(e),
                message="Failed to generate meal plan"
            )
    
    def generate_meal_plan_direct(self, request: FrontendMealRequest) -> MealPlanResponse:
        """Generate meal plan directly from frontend preferences (like your example)"""
        try:
            # Extract user preferences from request
            user_data = request.user
            preferences_data = user_data.get("preferences", {})
            
            # Prepare state for meal optimizer agent
            state = {
                "preferences": preferences_data,
                "budget": preferences_data.get("dailyBudget", 200) * 7  # Weekly budget
            }
            
            # Generate meal plan using the agent
            result = meal_optimizer_agent(state, "Generate a personalized meal plan for me")
            
            # Get user ID if available
            user_id = user_data.get("userId", "anonymous")
            
            if result.get("success") and user_id != "anonymous":
                # Save to MongoDB if user is logged in
                try:
                    plan_id = self.mongo_service.save_meal_plan(
                        user_id, 
                        result["meal_plan"], 
                        preferences_data
                    )
                    result["planId"] = plan_id
                except Exception as e:
                    # Continue even if saving fails
                    print(f"Warning: Could not save meal plan: {e}")
            
            return self._format_response(result, user_id)
            
        except Exception as e:
            return MealPlanResponse(
                success=False,
                timestamp=datetime.now().isoformat(),
                error=str(e),
                message="Failed to generate meal plan"
            )
    
    def _format_response(self, result: Dict[str, Any], user_id: str) -> MealPlanResponse:
        """Format the response for API consumption"""
        if not result.get("success"):
            return MealPlanResponse(
                success=False,
                timestamp=datetime.now().isoformat(),
                error=result.get("error", "Unknown error"),
                message=result.get("message", "Failed to generate meal plan")
            )
        
        # Format the successful response
        formatted_data = {
            "userId": user_id,
            "planId": result.get("planId"),
            "mealPlan": result.get("meal_plan"),
            "userConstraints": result.get("user_constraints"),
            "datasetInfo": result.get("dataset_info"),
            "generatedAt": datetime.now().isoformat()
        }
        
        return MealPlanResponse(
            success=True,
            timestamp=datetime.now().isoformat(),
            data=formatted_data,
            message="Meal plan generated successfully"
        )
    
    def generate_meal_plan(self, request: MealPlanRequest) -> MealPlanResponse:
        """Generate meal plan using AI agent"""
        try:
            # Create session state from request
            session_state = {
                "preferences": {
                    "dietary": request.preferences.dietary,
                    "cuisines": request.preferences.cuisines,
                    "allergies": request.preferences.allergies,
                    "healthGoals": request.preferences.healthGoals,
                    "maxCalories": request.preferences.maxCalories,
                    "minProtein": request.preferences.minProtein,
                    "maxCarbs": request.preferences.maxCarbs,
                    "maxFats": request.preferences.maxFats
                },
                "budget": request.customBudget or request.preferences.dailyBudget,
                "userId": request.userId
            }
            
            # Create user message
            dietary_desc = " and ".join(session_state["preferences"]["dietary"])
            cuisines_desc = ", ".join(session_state["preferences"]["cuisines"])
            goals_desc = " and ".join(session_state["preferences"]["healthGoals"]).replace('-', ' ')
            allergies_desc = ", ".join(session_state["preferences"]["allergies"]) if session_state["preferences"]["allergies"] else "None"
            
            user_message = f"""Create a budget-smart single day meal plan based on my preferences:

🎯 Requirements:
- Diet: {dietary_desc}
- Cuisines: {cuisines_desc}
- Health goals: {goals_desc}
- Allergies to avoid: {allergies_desc}
- Daily Budget: ₹{session_state['budget']}

📊 Nutritional Targets:
- Calories: {session_state["preferences"]["maxCalories"]} kcal
- Protein: {session_state["preferences"]["minProtein"]}g
- Carbs: {session_state["preferences"]["maxCarbs"]}g
- Fats: {session_state["preferences"]["maxFats"]}g

Please provide cost-effective authentic Indian dishes from my recipe database."""
            
            # Generate meal plan using existing agent
            result = meal_optimizer_agent(session_state, user_message)
            
            # Format for MongoDB
            mongodb_response = format_mongodb_response(result, request.userId)
            
            return MealPlanResponse(**mongodb_response)
            
        except Exception as e:
            return MealPlanResponse(
                success=False,
                error=str(e),
                message="Failed to generate meal plan",
                timestamp=datetime.now().isoformat()
            )
    
    def search_recipes(self, request: RecipeSearchRequest) -> Dict[str, Any]:
        """Search recipes based on criteria"""
        try:
            recipes = recipes_search_flexible(
                dietary=request.dietary,
                allergies=request.allergies,
                cuisines=request.cuisines,
                kcal_min=150,
                kcal_max=800,
                protein_min=6,
                top_k=request.limit
            )
            
            # Filter by budget
            budget_filtered = [
                r for r in recipes 
                if r.get('cost_estimate', 50) <= request.maxBudget
            ]
            
            return {
                "success": True,
                "data": budget_filtered,
                "count": len(budget_filtered),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to search recipes",
                "timestamp": datetime.now().isoformat()
            }
    
    def get_dataset_statistics(self) -> Dict[str, Any]:
        """Get dataset statistics"""
        try:
            stats = get_dataset_stats()
            return {
                "success": True,
                "data": stats,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to get dataset statistics",
                "timestamp": datetime.now().isoformat()
            }
