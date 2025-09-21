# 🧪 Complete API Testing Guide - Meal Planner

## 📋 **Step-by-Step Testing Instructions**

### **Step 1: Environment Setup**

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Create `.env` file** in the root directory:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
MONGODB_URL=mongodb://localhost:27017
MONGO_DB_NAME=meal_planner
GEMINI_MODEL=gemini-2.0-flash
```

3. **Prepare Dataset**
```bash
python setup_data.py
```

---

### **Step 2: Start the API Server**

Run the server:
```bash
python start_api.py
```

Expected output:
```
🚀 Starting Meal Planner API...
📋 Configuration:
   MongoDB URL: mongodb://localhost:27017
   Database: meal_planner
🌐 API Endpoints:
   Health Check: http://localhost:8000/health
   Frontend API: http://localhost:8000/api/meal-plan/frontend
   Documentation: http://localhost:8000/docs
🔧 Starting server...
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

### **Step 3: Test API Health (Browser/Postman)**

**URL:** `GET http://localhost:8000/health`

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "ai-meal-planner",
  "version": "2.1.0"
}
```

---

### **Step 4: Postman Testing - Frontend Direct Method**

**🎯 This is your main use case!**

#### **Request Configuration:**
- **Method:** `POST`
- **URL:** `http://localhost:8000/api/meal-plan/frontend`
- **Headers:**
  ```
  Content-Type: application/json
  ```

#### **Body (Raw JSON) - Demo Data:**
```json
{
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
```

#### **Alternative Test Bodies:**

**Budget-Friendly Vegetarian:**
```json
{
  "user": {
    "userId": "budget_user_456",
    "preferences": {
      "dietary": ["vegetarian"],
      "cuisines": ["Gujarati", "South Indian"],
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
```

**High-Protein Fitness Focus:**
```json
{
  "user": {
    "userId": "fitness_user_789",
    "preferences": {
      "dietary": ["vegetarian"],
      "cuisines": ["North Indian", "Punjabi", "South Indian"],
      "allergies": ["nuts"],
      "healthGoals": ["muscle-building", "weight-gain"],
      "maxCalories": 2800,
      "minProtein": 140,
      "maxCarbs": 350,
      "maxFats": 100,
      "dailyBudget": 400
    }
  }
}
```

---

### **Step 5: Expected Response Format**

**Successful Response (Status: 200):**
```json
{
  "success": true,
  "timestamp": "2025-01-01T12:00:00",
  "data": {
    "userId": "demo_user_123",
    "planId": "uuid-generated-plan-id",
    "mealPlan": {
      "plan_summary": "7-day budget-conscious vegetarian meal plan...",
      "total_daily_calories": 2180,
      "total_daily_protein": 88,
      "days": [
        {
          "day_number": 1,
          "day_name": "Day 1",
          "meals": [
            {
              "meal_type": "breakfast",
              "meal_idea": "Masala Dosa",
              "target_calories": 550,
              "target_protein": 22,
              "selected_recipe": {
                "recipe_id": 123,
                "name": "Masala Dosa",
                "dish_name": "South Indian Dosa",
                "cuisine": "South Indian",
                "calories": 320,
                "protein": 12,
                "carbs": 45,
                "fats": 8,
                "prep_time": 45,
                "cost_estimate": 85,
                "ingredients": "Rice, lentils, potatoes, spices...",
                "recipe_link": "https://example.com/masala-dosa"
              }
            }
          ]
        }
      ],
      "actual_daily_calories": 2150,
      "actual_daily_protein": 86,
      "estimated_daily_cost": 285,
      "constraints_met": {
        "calories": true,
        "protein": true,
        "budget": true
      }
    },
    "userConstraints": {
      "dietary": ["vegetarian"],
      "cuisines": ["North Indian", "Gujarati"],
      "allergies": ["dairy"]
    }
  },
  "message": "Meal plan generated successfully"
}
```

---

### **Step 6: Error Testing**

#### **Test Invalid Request:**
```json
{
  "user": {
    "preferences": {
      "dietary": ["invalid_diet"],
      "maxCalories": "invalid_number"
    }
  }
}
```

**Expected Error Response (Status: 422):**
```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["body", "user", "preferences", "maxCalories"],
      "msg": "Input should be a valid integer"
    }
  ]
}
```

---

### **Step 7: MongoDB User-Based Testing (Optional)**

If you have MongoDB running and want to test user-based requests:

#### **First, Insert Test User in MongoDB:**
```javascript
// MongoDB Command (use MongoDB Compass or CLI)
db.users.insertOne({
  "userId": "test_mongo_user",
  "email": "test@example.com",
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
  },
  "createdAt": new Date()
});
```

#### **Then Test User-Based Endpoint:**
- **Method:** `POST`
- **URL:** `http://localhost:8000/api/meal-plan/user`
- **Body:**
```json
{
  "userId": "test_mongo_user",
  "message": "Generate a healthy meal plan for me",
  "customBudget": 350,
  "days": 7
}
```

---

### **Step 8: Postman Collection Setup**

**Create a Postman Collection with these requests:**

1. **Health Check** - `GET /health`
2. **Frontend Direct** - `POST /api/meal-plan/frontend`
3. **User-Based** - `POST /api/meal-plan/user`
4. **Recipe Search** - `POST /api/recipes/search`
5. **Dataset Stats** - `GET /api/dataset/stats`

---

### **Step 9: Quick Command Line Testing**

**Alternative to Postman - using curl:**

```bash
# Health Check
curl http://localhost:8000/health

# Frontend Meal Plan
curl -X POST http://localhost:8000/api/meal-plan/frontend \
  -H "Content-Type: application/json" \
  -d '{
    "user": {
      "userId": "demo_user",
      "preferences": {
        "dietary": ["vegetarian"],
        "cuisines": ["North Indian"],
        "allergies": [],
        "healthGoals": ["general-health"],
        "maxCalories": 2000,
        "minProtein": 70,
        "maxCarbs": 250,
        "maxFats": 70,
        "dailyBudget": 200
      }
    }
  }'
```

---

### **Step 10: Integration with Your Frontend**

**JavaScript/React Example:**
```javascript
const generateMealPlan = async (userPreferences) => {
  try {
    const response = await fetch('http://localhost:8000/api/meal-plan/frontend', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user: {
          userId: userPreferences.userId,
          preferences: userPreferences.preferences
        }
      })
    });
    
    const result = await response.json();
    
    if (result.success) {
      console.log('Meal plan generated:', result.data.mealPlan);
      return result.data;
    } else {
      console.error('Error:', result.error);
      return null;
    }
  } catch (error) {
    console.error('Network error:', error);
    return null;
  }
};
```

---

### **🔍 Troubleshooting**

**Common Issues:**

1. **Port 8000 in use:**
   ```bash
   # Change port in start_api.py or kill existing process
   netstat -ano | findstr :8000
   taskkill /PID <PID_NUMBER> /F
   ```

2. **Missing GEMINI_API_KEY:**
   - Get key from: https://aistudio.google.com
   - Add to `.env` file

3. **Dataset not found:**
   ```bash
   python setup_data.py
   ```

4. **MongoDB connection issues:**
   - API works without MongoDB for direct frontend requests
   - Only user-based requests need MongoDB

**API Documentation:** Visit `http://localhost:8000/docs` for interactive API docs!

---

### **🎯 Summary for Your Use Case:**

For your frontend integration, you primarily need:
- **Endpoint:** `POST /api/meal-plan/frontend`
- **Your exact JSON format** works perfectly
- **Response** contains complete meal plan with recipes, nutrition, and costs
- **No MongoDB required** for direct frontend requests
- **Meal plans are automatically saved** if user has a valid userId

The API is ready for production use with your React/Next.js frontend! 🚀