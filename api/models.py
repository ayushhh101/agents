# ai-agent-service/api/models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class UserPreferences(BaseModel):
    dietary: List[str] = ["vegetarian"]
    cuisines: List[str] = ["North Indian", "South Indian"]
    allergies: List[str] = []
    healthGoals: List[str] = ["general-health"]
    maxCalories: int = Field(ge=1000, le=4000, default=2000)
    minProtein: int = Field(ge=20, le=200, default=50)
    maxCarbs: int = Field(ge=50, le=500, default=250)
    maxFats: int = Field(ge=20, le=150, default=80)
    dailyBudget: float = Field(ge=50, le=1000, default=200)

# Request models for different scenarios
class MealPlanRequest(BaseModel):
    userId: str
    preferences: UserPreferences
    date: Optional[str] = None
    customBudget: Optional[float] = None

class UserBasedMealRequest(BaseModel):
    """Request model for frontend - uses user ID to fetch preferences from MongoDB"""
    userId: str
    message: Optional[str] = "Generate a personalized meal plan for me"
    customBudget: Optional[float] = None
    days: Optional[int] = Field(ge=1, le=14, default=7)

class FrontendMealRequest(BaseModel):
    """Direct request model with user preferences (like your example)"""
    user: Dict[str, Any]  # Contains the user object with preferences

class NutritionInfo(BaseModel):
    calories: float
    protein: float
    carbs: float
    fats: float
    fiber: float = 0
    sugar: float = 0

class RecipeInfo(BaseModel):
    id: int
    name: str
    cuisine: str
    prepTime: int
    servings: int = 2
    difficulty: str = "Medium"
    nutrition: NutritionInfo
    cost: Dict[str, Any]
    ingredients: List[str]
    instructions: List[str]
    dietaryTags: List[str]
    allergens: List[str]
    links: Dict[str, str]
    source: Dict[str, Any]

class MealInfo(BaseModel):
    mealType: str
    recipe: RecipeInfo
    rationale: str
    targetNutrition: Dict[str, float]

class DailySummary(BaseModel):
    nutrition: NutritionInfo
    budget: Dict[str, Any]
    timing: Dict[str, float]

class MealPlanResponse(BaseModel):
    success: bool
    timestamp: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    message: Optional[str] = None

class RecipeSearchRequest(BaseModel):
    dietary: List[str] = ["vegetarian"]
    cuisines: List[str] = []
    allergies: List[str] = []
    maxBudget: float = 100
    limit: int = 20

# MongoDB User Models
class MongoUser(BaseModel):
    """User model as stored in MongoDB"""
    _id: Optional[str] = None
    userId: str
    email: str
    preferences: UserPreferences
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

class MealPlanHistory(BaseModel):
    """Meal plan history model for MongoDB"""
    _id: Optional[str] = None
    userId: str
    planId: str
    mealPlan: Dict[str, Any]
    preferences: UserPreferences
    createdAt: datetime
    feedback: Optional[Dict[str, Any]] = None
