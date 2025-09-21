# ai-agent-service/api/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

from api.models import (
    MealPlanRequest, MealPlanResponse, RecipeSearchRequest,
    UserBasedMealRequest, FrontendMealRequest
)
from api.services import MealPlanService
from api.mongodb_adapter import MongoDBMealPlanAdapter

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Meal Planner Service",
    description="AI-powered meal planning with budget optimization and MongoDB integration",
    version="2.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5000"],  # Frontend and Backend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize service
meal_service = MealPlanService()

# Initialize MongoDB adapter
mongodb_adapter = MongoDBMealPlanAdapter(
    mongodb_url=os.getenv("MONGODB_URL", "mongodb://localhost:27017"),
    db_name=os.getenv("MONGO_DB_NAME", "meal_planner")
)

@app.get("/")
async def root():
    return {
        "service": "AI Meal Planner",
        "version": "2.1.0",
        "status": "healthy",
        "endpoints": {
            "generate_meal_plan": "/api/meal-plan/generate",
            "generate_user_plan": "/api/meal-plan/user",
            "generate_frontend_plan": "/api/meal-plan/frontend",
            "search_recipes": "/api/recipes/search",
            "dataset_stats": "/api/dataset/stats"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ai-meal-planner",
        "version": "2.1.0"
    }

@app.post("/api/meal-plan/generate", response_model=MealPlanResponse)
async def generate_meal_plan(request: MealPlanRequest):
    """Generate AI-powered meal plan (legacy endpoint)"""
    try:
        result = meal_service.generate_meal_plan(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/meal-plan/user", response_model=MealPlanResponse)
async def generate_user_meal_plan(request: UserBasedMealRequest):
    """Generate meal plan for user by fetching preferences from MongoDB"""
    try:
        result = meal_service.generate_meal_plan_for_user(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/meal-plan/frontend", response_model=MealPlanResponse)
async def generate_frontend_meal_plan(request: FrontendMealRequest):
    """Generate meal plan directly from frontend with user preferences"""
    try:
        result = meal_service.generate_meal_plan_direct(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/recipes/search")
async def search_recipes(request: RecipeSearchRequest):
    """Search recipes with filters"""
    try:
        result = meal_service.search_recipes(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/dataset/stats")
async def get_dataset_stats():
    """Get dataset statistics"""
    try:
        result = meal_service.get_dataset_statistics()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/cuisines")
async def get_available_cuisines():
    """Get list of available cuisines"""
    cuisines = [
        {"id": "north-indian", "name": "North Indian", "popular": True},
        {"id": "south-indian", "name": "South Indian", "popular": True},
        {"id": "gujarati", "name": "Gujarati", "popular": True},
        {"id": "punjabi", "name": "Punjabi", "popular": True},
        {"id": "maharashtrian", "name": "Maharashtrian", "popular": False},
        {"id": "bengali", "name": "Bengali", "popular": False},
        {"id": "rajasthani", "name": "Rajasthani", "popular": False},
        {"id": "kerala", "name": "Kerala", "popular": False}
    ]
    
    return {
        "success": True,
        "data": cuisines,
        "count": len(cuisines)
    }


class MongoDBDirectRequest(BaseModel):
    """Request model for direct MongoDB meal plan creation"""
    user: Dict[str, Any]
    
    class Config:
        json_schema_extra = {
            "example": {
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
        }

@app.post("/api/meal-plan/mongodb", response_model=Dict[str, Any])
async def generate_and_save_to_mongodb(request: MongoDBDirectRequest):
    """
    Generate meal plan and save directly to MongoDB (Node.js backend compatible)
    """
    try:
        # Extract user ID from request.user
        user_id = "default_user"
        if 'userId' in request.user:
            user_id = request.user['userId']
        elif 'id' in request.user:
            user_id = request.user['id']
        
        print(f"🔍 Using user ID: {user_id}")
        
        # Create FrontendMealRequest from the request
        frontend_request = FrontendMealRequest(user=request.user)
        
        # Generate meal plan using existing service (sync method, no await)
        result = meal_service.generate_meal_plan_direct(frontend_request)
        
        # Convert Pydantic model to dictionary if needed
        if hasattr(result, "model_dump"):
            result_dict = result.model_dump()
        elif hasattr(result, "dict"):
            result_dict = result.dict()
        else:
            result_dict = result  # Already a dict
            
        # Check success status
        if not result_dict.get("success"):
            raise HTTPException(status_code=400, detail=result_dict.get("error", "Failed to generate meal plan"))
        
        # Connect to MongoDB and save
        mongodb_adapter.connect_sync()
        # Pass the dictionary version to MongoDB adapter
        mongo_result = mongodb_adapter.save_meal_plan_sync(result_dict, user_id)
        mongodb_adapter.close()
        
        if not mongo_result.get("success"):
            raise HTTPException(status_code=500, detail=mongo_result.get("error", "Failed to save to MongoDB"))
        
        return {
            "success": True,
            "message": "Meal plan generated and saved to MongoDB successfully",
            "data": {
                "aiResponse": result,
                "mongoResult": mongo_result,
                "mealPlanId": mongo_result.get("mealPlan", {}).get("id"),
                "operation": mongo_result.get("operation", "created")
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in MongoDB endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Simple MongoDB test endpoint that doesn't depend on other services
@app.post("/api/meal-plan/mongodb-test", response_model=Dict[str, Any])
async def test_mongodb_connection(request: Dict[str, Any] = None):
    """
    Test MongoDB connection and save a simple document
    """
    try:
        # Connect to MongoDB
        mongodb_adapter.connect_sync()
        
        # Create a simple test document
        test_doc = {
            "id": f"test_{uuid.uuid4().hex[:8]}",
            "timestamp": datetime.utcnow().isoformat(),
            "test": True,
            "message": "MongoDB connection test successful",
            "request": request
        }
        
        # Save to a test collection
        result = mongodb_adapter.db.test_collection.insert_one(test_doc)
        mongodb_adapter.close()
        
        # Convert ObjectId to string for JSON serialization
        test_doc["_id"] = str(result.inserted_id)
        
        return {
            "success": True,
            "message": "MongoDB test successful",
            "connectionStatus": "Connected",
            "testDocument": test_doc
        }
        
    except Exception as e:
        print(f"❌ MongoDB test failed: {str(e)}")
        return {
            "success": False,
            "message": "MongoDB test failed",
            "error": str(e),
            "connectionInfo": {
                "url": mongodb_adapter.mongodb_url.split("@")[1] if "@" in mongodb_adapter.mongodb_url else "hidden",
                "database": mongodb_adapter.db_name
            }
        }


@app.post("/api/meal-plan/nodejs-format", response_model=Dict[str, Any])
async def generate_nodejs_compatible_meal_plan(request: FrontendMealRequest):
    """
    Generate meal plan in Node.js backend compatible format (without saving to MongoDB)
    """
    try:
        # Generate meal plan using existing service (sync method, no await)
        result = meal_service.generate_meal_plan_direct(request)
        
        # Convert Pydantic model to dictionary if needed
        if hasattr(result, "model_dump"):
            result_dict = result.model_dump()
        elif hasattr(result, "dict"):
            result_dict = result.dict()
        else:
            result_dict = result  # Already a dict
            
        if not result_dict.get("success"):
            raise HTTPException(status_code=400, detail=result_dict.get("error", "Failed to generate meal plan"))
        
        # Extract user ID from request.user
        user_id = "default_user"
        if hasattr(request, 'user') and request.user:
            # Check if userId is in the user object
            if hasattr(request.user, 'userId'):
                user_id = request.user.userId
            elif isinstance(request.user, dict) and 'userId' in request.user:
                user_id = request.user['userId']
            elif hasattr(request.user, 'id'):
                user_id = request.user.id
            elif isinstance(request.user, dict) and 'id' in request.user:
                user_id = request.user['id']
        
        # Transform to Node.js format without saving
        from api.mongodb_adapter import transform_meal_plan_for_nodejs
        transformed_plan = transform_meal_plan_for_nodejs(result_dict, user_id)
        
        return {
            "success": True,
            "message": "Meal plan generated in Node.js compatible format",
            "data": {
                "originalResponse": result,
                "nodeJsFormat": transformed_plan,
                "mealPlanId": transformed_plan.get("id"),
                "userId": user_id
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


class MongoMealPlanRequest(BaseModel):
    """Request model for direct MongoDB meal plan creation"""
    userId: str
    user: Dict[str, Any]
    
    class Config:
        json_schema_extra = {
            "example": {
                "userId": "user123",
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
        }


@app.post("/api/meal-plan/create-mongodb", response_model=Dict[str, Any])
async def create_meal_plan_for_mongodb(request: MongoMealPlanRequest):
    """
    Create meal plan specifically for MongoDB storage with user-provided userId
    """
    try:
        # Create FrontendMealRequest from the MongoDB request
        frontend_request = FrontendMealRequest(user=request.user)
        
        # Generate meal plan using existing service (sync method, no await)
        result = meal_service.generate_meal_plan_direct(frontend_request)
        
        # Convert Pydantic model to dictionary if needed
        if hasattr(result, "model_dump"):
            result_dict = result.model_dump()
        elif hasattr(result, "dict"):
            result_dict = result.dict()
        else:
            result_dict = result  # Already a dict
            
        if not result_dict.get("success"):
            raise HTTPException(status_code=400, detail=result_dict.get("error", "Failed to generate meal plan"))
        
        # Connect to MongoDB and save with provided userId
        mongodb_adapter.connect_sync()
        mongo_result = mongodb_adapter.save_meal_plan_sync(result_dict, request.userId)
        mongodb_adapter.close()
        
        if not mongo_result.get("success"):
            raise HTTPException(status_code=500, detail=mongo_result.get("error", "Failed to save to MongoDB"))
        
        # Return in Node.js backend format
        meal_plan = mongo_result.get("mealPlan", {})
        
        return {
            "success": True,
            "message": "Meal plan created successfully",
            "mealPlan": meal_plan
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
