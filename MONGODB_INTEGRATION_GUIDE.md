# MongoDB Integration Guide for AI Meal Planner

## Overview
This guide shows how to connect your Python AI meal planner to your Node.js MongoDB backend seamlessly.

## 🔧 Setup Steps

### 1. Environment Configuration
Create/update your `.env` file:
```env
# AI Agent Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash

# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
MONGO_DB_NAME=meal_planner

# Collection name (should match your Node.js backend)
MEAL_PLANS_COLLECTION=mealplans
```

### 2. Install Required Dependencies
```bash
# Activate your environment first
.\nourish-app-env\Scripts\activate

# Install MongoDB dependencies
pip install pymongo motor
```

### 3. MongoDB Collection Schema
Your Node.js backend expects this structure:
```javascript
{
  id: String,              // Unique meal plan ID
  userId: ObjectId,        // Reference to user
  date: String,            // YYYY-MM-DD format
  theme: String,           // e.g., "South Indian Muscle-Building"
  strategy: {
    nutritional: String,
    budget: String
  },
  meals: [{
    mealType: String,      // breakfast, lunch, dinner
    dishName: String,
    cuisine: String,
    calories: Number,
    protein: Number,
    cost: Number,
    rationale: String,
    recipe: Object,
    nutritionalInfo: Object,
    ingredients: String,
    instructions: String,
    prepTime: Number,
    recipeLink: String,
    imageLink: String
  }],
  dailySummary: {
    totalCalories: Number,
    totalProtein: Number,
    totalCarbs: Number,
    totalFats: Number,
    totalCost: Number,
    budgetUtilization: Number,
    savings: Number,
    nutritionalBalance: Object
  },
  compliance: {
    caloriesCompliance: Boolean,
    proteinCompliance: Boolean,
    budgetCompliance: Boolean,
    dietaryCompliance: Boolean,
    allergenCompliance: Boolean,
    overallScore: Number
  },
  analysis: Object,
  isActive: Boolean,
  createdAt: Date,
  updatedAt: Date
}
```

## 🚀 API Endpoints

### 1. Generate and Save to MongoDB
```http
POST /api/meal-plan/mongodb
Content-Type: application/json

{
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
```

**Response:**
```json
{
  "success": true,
  "message": "Meal plan generated and saved to MongoDB successfully",
  "data": {
    "aiResponse": { /* Original AI response */ },
    "mongoResult": {
      "success": true,
      "message": "Meal plan created successfully",
      "mealPlan": { /* MongoDB document */ },
      "operation": "created"
    },
    "mealPlanId": "meal_plan_abc123",
    "operation": "created"
  }
}
```

### 2. Generate Node.js Compatible Format (No Save)
```http
POST /api/meal-plan/nodejs-format
Content-Type: application/json

{
  "user": {
    "preferences": {
      "dietary": ["vegetarian"],
      "cuisines": ["South Indian", "Gujarati"]
    }
  }
}
```

### 3. Create with Specific User ID
```http
POST /api/meal-plan/create-mongodb
Content-Type: application/json

{
  "userId": "60d5ec49f8b3f3001f5e4b8a",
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
```

## 🔄 Integration with Node.js Backend

### Option 1: Direct MongoDB Integration
Your Python FastAPI saves directly to MongoDB, then your Node.js backend can query it:

```javascript
// In your Node.js backend
const mealPlan = await MealPlan.findOne({ id: mealPlanId });
```

### Option 2: API-to-API Communication
Your Node.js backend calls your Python FastAPI:

```javascript
// In your Node.js backend
const response = await fetch('http://localhost:8000/api/meal-plan/nodejs-format', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user: {
      preferences: userPreferences,
      constraints: userConstraints
    }
  })
});

const { data } = await response.json();
const nodeJsCompatiblePlan = data.nodeJsFormat;

// Save using your existing Node.js route
const mealPlan = new MealPlan(nodeJsCompatiblePlan);
await mealPlan.save();
```

## 🧪 Testing the Integration

### Test 1: Generate and Save to MongoDB
```bash
curl -X POST "http://localhost:8000/api/meal-plan/mongodb" \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

### Test 2: Verify in Node.js Backend
```javascript
// In your Node.js application
const mealPlan = await MealPlan.findOne().sort({ createdAt: -1 });
console.log("Latest meal plan:", mealPlan);
```

## 🔧 Troubleshooting

### Common Issues:

1. **MongoDB Connection Failed**
   - Check if MongoDB is running: `mongod --version`
   - Verify MONGODB_URL in .env file
   - Ensure MongoDB port (27017) is not blocked

2. **Module Import Errors**
   - Install missing packages: `pip install pymongo motor`
   - Activate correct environment: `.\nourish-app-env\Scripts\activate`

3. **Schema Mismatch**
   - The transformer automatically converts AI response to Node.js format
   - Check transformation in `mongodb_adapter.py`

4. **Authentication Issues**
   - If MongoDB requires auth, update URL: `mongodb://username:password@localhost:27017`

## 📊 Data Flow

```
Frontend Request 
    ↓
Python FastAPI (/api/meal-plan/mongodb)
    ↓
AI Meal Optimizer Agent
    ↓
Transform to Node.js Schema
    ↓
Save to MongoDB
    ↓
Node.js Backend can query directly
    ↓
Frontend receives meal plan
```

## 🎯 Key Benefits

1. **Seamless Integration**: AI responses automatically transformed to Node.js schema
2. **Dual Format Support**: Get both AI format and Node.js format
3. **Direct MongoDB Storage**: No need for additional API calls between services  
4. **Backward Compatibility**: Original AI endpoints still work
5. **Flexible User Management**: Support for custom user IDs

## 🚀 Quick Start Commands

```bash
# 1. Activate environment
.\nourish-app-env\Scripts\activate

# 2. Install dependencies
pip install pymongo motor

# 3. Start the API server
python start_api.py

# 4. Test the integration
curl -X POST "http://localhost:8000/api/meal-plan/mongodb" \
  -H "Content-Type: application/json" \
  -d '{"user": {"preferences": {"dietary": ["vegetarian"], "cuisines": ["South Indian"]}}}'
```

Your AI meal planner is now fully integrated with your MongoDB backend! 🎉