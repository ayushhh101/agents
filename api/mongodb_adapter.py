"""
MongoDB Adapter Service - Transform AI agent responses to Node.js backend schema
"""

import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
import pymongo
from pymongo import MongoClient
import os
import certifi
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel

# Helper function to ensure we have a dictionary
def ensure_dict(obj):
    """Convert Pydantic models to dict if needed"""
    if hasattr(obj, "model_dump"):
        # Pydantic v2
        return obj.model_dump()
    elif hasattr(obj, "dict"):
        # Older Pydantic versions
        return obj.dict()
    elif isinstance(obj, dict):
        # Already a dict
        return obj
    else:
        # Other object - try to convert to dict if possible
        try:
            return dict(obj)
        except Exception:
            return obj


class MongoDBMealPlanAdapter:
    """Adapter to transform AI meal plan responses to MongoDB-compatible format"""
    
    def __init__(self, mongodb_url: str = None, db_name: str = "meal_planner"):
        self.mongodb_url = mongodb_url or os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        self.db_name = db_name
        self.client = None
        self.db = None
    
    async def connect(self):
        """Connect to MongoDB asynchronously"""
        try:
            self.client = AsyncIOMotorClient(self.mongodb_url)
            self.db = self.client[self.db_name]
            # Test connection
            await self.client.admin.command('ping')
            print(f"✅ Connected to MongoDB: {self.db_name}")
            return True
        except Exception as e:
            print(f"❌ MongoDB connection failed: {str(e)}")
            return False
    
    def connect_sync(self):
        """Connect to MongoDB synchronously"""
        try:
            import certifi
            # Use a proper connection with SSL certificates
            self.client = MongoClient(
                self.mongodb_url,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=5000  # 5 second timeout
            )
            self.db = self.client[self.db_name]
            # Test connection
            self.client.admin.command('ping')
            print(f"✅ Connected to MongoDB: {self.db_name}")
            return True
        except Exception as e:
            print(f"❌ MongoDB connection failed: {str(e)}")
            print(f"MongoDB URL: {self.mongodb_url}")
            return False
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
    
    def transform_ai_response_to_mongodb(self, ai_response: Union[Dict[str, Any], BaseModel], user_id: str) -> Dict[str, Any]:
        """
        Transform AI agent response to Node.js backend schema
        
        AI Response Structure:
        {
            "success": true,
            "data": {
                "planId": "local_...",
                "mealPlan": { ... },
                "userConstraints": { ... }
            }
        }
        
        Node.js Backend Expected Schema:
        {
            "id": "unique_id",
            "userId": ObjectId,
            "date": "YYYY-MM-DD",
            "theme": "string",
            "strategy": { nutritional: "...", budget: "..." },
            "meals": [...],
            "dailySummary": { ... },
            "compliance": { ... },
            "analysis": { ... },
            "isActive": true,
            "createdAt": Date,
            "updatedAt": Date
        }
        """
        # Ensure we're working with a dict
        ai_response = ensure_dict(ai_response)
        
        if not ai_response.get("success") or not ai_response.get("data"):
            raise ValueError("Invalid AI response format")
        
        data = ai_response["data"]
        meal_plan = data.get("mealPlan", {})
        user_constraints = data.get("userConstraints", {})
        
        # Generate unique ID for the meal plan
        plan_id = data.get("planId", f"meal_plan_{uuid.uuid4().hex[:12]}")
        
        # Transform meals to match exact Node.js schema
        transformed_meals = []
        for meal in meal_plan.get("meals", []):
            recipe_data = meal.get("selected_recipe", {})
            
            # Parse ingredients and instructions
            ingredients_raw = recipe_data.get("ingredients", "")
            if isinstance(ingredients_raw, str):
                ingredients = [ing.strip() for ing in ingredients_raw.split(",") if ing.strip()]
            else:
                ingredients = ingredients_raw if isinstance(ingredients_raw, list) else []
            
            instructions_raw = recipe_data.get("instructions", "")
            if isinstance(instructions_raw, str):
                instructions = [inst.strip() for inst in instructions_raw.split("\n") if inst.strip()]
            else:
                instructions = instructions_raw if isinstance(instructions_raw, list) else []
            
            # Parse dietary tags
            dietary_tags_raw = recipe_data.get("dietary_tags", "")
            if isinstance(dietary_tags_raw, str):
                dietary_tags = [tag.strip() for tag in dietary_tags_raw.split(",") if tag.strip()]
            else:
                dietary_tags = dietary_tags_raw if isinstance(dietary_tags_raw, list) else []
            
            # Parse allergens
            allergens_raw = recipe_data.get("allergens", "")
            if isinstance(allergens_raw, str):
                allergens = [allergen.strip() for allergen in allergens_raw.split(",") if allergen.strip()]
            else:
                allergens = allergens_raw if isinstance(allergens_raw, list) else []
            
            transformed_meal = {
                "mealType": meal.get("meal_type", "unknown"),
                "recipe": {
                    "id": recipe_data.get("recipe_id", 0),
                    "name": recipe_data.get("recipe_name", "Unknown Dish"),
                    "cuisine": recipe_data.get("cuisine", "Indian"),
                    "prepTime": recipe_data.get("prep_time_min", 30),
                    "servings": 2,
                    "difficulty": "Medium",
                    "nutrition": {
                        "calories": recipe_data.get("calories", 0),
                        "protein": recipe_data.get("protein", 0),
                        "carbs": recipe_data.get("carbs", 0),
                        "fats": recipe_data.get("fats", 0),
                        "fiber": recipe_data.get("fiber", 0),
                        "sugar": 0
                    },
                    "cost": {
                        "total": recipe_data.get("cost_estimate", 0),
                        "perServing": recipe_data.get("cost_estimate", 0) / 2,
                        "budgetFriendly": recipe_data.get("budget_friendly", True),
                        "valueScore": recipe_data.get("value_for_money", 1.0)
                    },
                    "ingredients": ingredients,
                    "instructions": instructions,
                    "dietaryTags": dietary_tags,
                    "allergens": allergens,
                    "links": {
                        "recipe": recipe_data.get("recipe_link", ""),
                        "image": recipe_data.get("image_link", "")
                    },
                    "source": {
                        "database": recipe_data.get("from_user_database", True),
                        "nutritionSource": recipe_data.get("nutrition_source", "database"),
                        "matchScore": recipe_data.get("match_score", 0)
                    }
                },
                "rationale": meal.get("rationale", ""),
                "targetNutrition": {
                    "calories": meal.get("target_calories", 0),
                    "protein": meal.get("target_protein", 0),
                    "budget": meal.get("target_cost", 0)
                }
            }
            transformed_meals.append(transformed_meal)
        
        # Create daily summary matching exact Node.js schema
        budget_analysis = meal_plan.get("budget_analysis", {})
        daily_summary = {
            "nutrition": {
                "calories": meal_plan.get("actual_daily_calories", 0),
                "protein": meal_plan.get("actual_daily_protein", 0),
                "carbs": meal_plan.get("actual_daily_carbs", 0),
                "fats": meal_plan.get("actual_daily_fats", 0),
                "fiber": sum(meal.get("selected_recipe", {}).get("fiber", 0) for meal in meal_plan.get("meals", [])),
                "sugar": 0
            },
            "budget": {
                "planned": budget_analysis.get("daily_budget", 300),
                "actual": budget_analysis.get("actual_cost", 0),
                "savings": budget_analysis.get("savings", 0),
                "utilization": budget_analysis.get("budget_utilization", 100),
                "efficiency": budget_analysis.get("budget_efficiency", "Good"),
                "costPerCalorie": budget_analysis.get("cost_per_calorie", 0),
                "costPerProtein": budget_analysis.get("cost_per_protein", 0)
            },
            "timing": {
                "totalPrepTime": sum(meal.get("selected_recipe", {}).get("prep_time_min", 0) for meal in meal_plan.get("meals", [])),
                "averagePrepTime": sum(meal.get("selected_recipe", {}).get("prep_time_min", 0) for meal in meal_plan.get("meals", [])) / max(len(meal_plan.get("meals", [])), 1)
            }
        }
        
        # Create compliance tracking matching exact Node.js schema
        constraints_met = meal_plan.get("constraints_met", {})
        compliance = {
            "nutritionTargets": {
                "calories": constraints_met.get("calories", False),
                "protein": constraints_met.get("protein", False),
                "carbs": constraints_met.get("carbs", False),
                "fats": constraints_met.get("fats", False),
                "budget": constraints_met.get("budget", False)
            },
            "dietaryRestrictions": True,  # Assuming dietary restrictions are met
            "allergenFree": True,  # Assuming allergen restrictions are met
            "budgetCompliant": constraints_met.get("budget", True)
        }
        
        # Create analysis matching exact Node.js schema
        db_analysis = meal_plan.get("database_analysis", {})
        analysis = {
            "database": {
                "recipesAnalyzed": db_analysis.get("total_available_recipes", 0),
                "matchSuccessRate": db_analysis.get("match_success_rate", 0),
                "uniqueRecipes": db_analysis.get("unique_recipes_used", 0),
                "utilization": db_analysis.get("database_utilization", "Good")
            },
            "cuisineDistribution": meal_plan.get("cuisine_distribution", {}),
            "warnings": []
        }
        
        # Create the final MongoDB document
        mongodb_document = {
            "id": plan_id,
            "userId": user_id,  # Will be converted to ObjectId by MongoDB
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
            "theme": meal_plan.get("daily_theme", "Balanced Indian Cuisine"),
            "strategy": {
                "nutritional": meal_plan.get("nutritional_strategy", "Balanced nutrition approach"),
                "budget": meal_plan.get("budget_strategy", "Cost-effective meal selection")
            },
            "meals": transformed_meals,
            "dailySummary": daily_summary,
            "compliance": compliance,
            "analysis": analysis,
            "isActive": True,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            # Additional fields for reference
            "originalAIResponse": ai_response,  # Keep original for debugging
            "version": "1.0",
            "source": "ai_meal_optimizer"
        }
        
        return mongodb_document
    
    async def save_meal_plan_async(self, ai_response: Union[Dict[str, Any], BaseModel], user_id: str) -> Dict[str, Any]:
        """Save transformed meal plan to MongoDB asynchronously"""
        try:
            # Convert Pydantic model to dict if needed
            ai_response_dict = ensure_dict(ai_response)
            
            # Transform the response
            mongodb_doc = self.transform_ai_response_to_mongodb(ai_response_dict, user_id)
            
            # Check if meal plan with this ID already exists
            existing = await self.db.mealplans.find_one({"id": mongodb_doc["id"]})
            if existing:
                # Update existing
                result = await self.db.mealplans.update_one(
                    {"id": mongodb_doc["id"]},
                    {"$set": {**mongodb_doc, "updatedAt": datetime.utcnow()}}
                )
                mongodb_doc["_id"] = existing["_id"]
                operation = "updated"
            else:
                # Insert new
                result = await self.db.mealplans.insert_one(mongodb_doc)
                mongodb_doc["_id"] = result.inserted_id
                operation = "created"
            
            print(f"✅ Meal plan {operation} in MongoDB with ID: {mongodb_doc['id']}")
            
            # Return result compatible with Node.js backend
            return {
                "success": True,
                "message": f"Meal plan {operation} successfully",
                "mealPlan": mongodb_doc,
                "operation": operation
            }
            
        except Exception as e:
            print(f"❌ Error saving to MongoDB: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to save meal plan: {str(e)}",
                "mealPlan": None
            }
    
    def save_meal_plan_sync(self, ai_response: Union[Dict[str, Any], BaseModel], user_id: str) -> Dict[str, Any]:
        """Save transformed meal plan to MongoDB synchronously"""
        try:
            # Make sure we're working with a dict (not a Pydantic model)
            ai_response_dict = ensure_dict(ai_response)
            
            # Transform the response
            mongodb_doc = self.transform_ai_response_to_mongodb(ai_response_dict, user_id)
            
            # Check if meal plan with this ID already exists
            existing = self.db.mealplans.find_one({"id": mongodb_doc["id"]})
            if existing:
                # Update existing
                result = self.db.mealplans.update_one(
                    {"id": mongodb_doc["id"]},
                    {"$set": {**mongodb_doc, "updatedAt": datetime.utcnow()}}
                )
                mongodb_doc["_id"] = existing["_id"]
                operation = "updated"
            else:
                # Insert new
                result = self.db.mealplans.insert_one(mongodb_doc)
                mongodb_doc["_id"] = result.inserted_id
                operation = "created"
            
            print(f"✅ Meal plan {operation} in MongoDB with ID: {mongodb_doc['id']}")
            
            # Convert ObjectId to string for JSON serialization
            mongodb_doc["_id"] = str(mongodb_doc["_id"])
            
            # Return result compatible with Node.js backend
            return {
                "success": True,
                "message": f"Meal plan {operation} successfully",
                "mealPlan": mongodb_doc,
                "operation": operation
            }
            
        except Exception as e:
            print(f"❌ Error saving to MongoDB: {str(e)}")
            return {
                "success": False,
                "error": f"Failed to save meal plan: {str(e)}",
                "mealPlan": None
            }


# Convenience functions
def create_mongodb_adapter(mongodb_url: str = None, db_name: str = "meal_planner") -> MongoDBMealPlanAdapter:
    """Create a new MongoDB adapter instance"""
    return MongoDBMealPlanAdapter(mongodb_url, db_name)


def transform_meal_plan_for_nodejs(ai_response: Union[Dict[str, Any], BaseModel], user_id: str) -> Dict[str, Any]:
    """Quick transform function without database connection"""
    adapter = MongoDBMealPlanAdapter()
    # Convert to dict if needed
    ai_response_dict = ensure_dict(ai_response)
    return adapter.transform_ai_response_to_mongodb(ai_response_dict, user_id)