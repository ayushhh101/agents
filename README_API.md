# Meal Optimizer Agent API

An AI-powered meal planning service with MongoDB integration for frontend applications.

## 🚀 Quick Start

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Setup Environment Variables**
Create a `.env` file:
```env
GEMINI_API_KEY=your_gemini_api_key_here
MONGODB_URL=mongodb://localhost:27017
MONGO_DB_NAME=meal_planner
GEMINI_MODEL=gemini-2.0-flash
```

3. **Prepare Data**
```bash
python setup_data.py
```

4. **Start API Server**
```bash
python start_api.py
```

The API will be available at `http://localhost:8000`

## 📱 Frontend Integration

### Option 1: Direct Request (Your Use Case)

Send user preferences directly from frontend:

```javascript
const response = await fetch('http://localhost:8000/api/meal-plan/frontend', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    user: {
      userId: "user123",
      preferences: {
        dietary: ["vegetarian"],
        cuisines: ["North Indian", "Gujarati"],
        allergies: ["dairy"],
        healthGoals: ["muscle-building"],
        maxCalories: 2200,
        minProtein: 90,
        maxCarbs: 200,
        maxFats: 75,
        dailyBudget: 300
      }
    }
  })
});

const mealPlan = await response.json();
```

### Option 2: User-Based Request (With MongoDB)

Fetch user preferences from MongoDB:

```javascript
const response = await fetch('http://localhost:8000/api/meal-plan/user', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    userId: "user123",
    message: "Generate a healthy meal plan for me",
    customBudget: 350,
    days: 7
  })
});

const mealPlan = await response.json();
```

## 🔗 API Endpoints

### Health Check
- **GET** `/health`
- Returns API status

### Generate Meal Plan (Frontend)
- **POST** `/api/meal-plan/frontend`
- Takes user preferences directly
- Perfect for your frontend use case

### Generate Meal Plan (User)
- **POST** `/api/meal-plan/user`
- Fetches user from MongoDB by userId
- Requires user to exist in database

### Search Recipes
- **POST** `/api/recipes/search`
- Search through recipe database

### Dataset Stats
- **GET** `/api/dataset/stats`
- Get dataset statistics

## 📊 Response Format

```json
{
  "success": true,
  "timestamp": "2025-01-01T12:00:00",
  "data": {
    "userId": "user123",
    "planId": "uuid-here",
    "mealPlan": {
      "days": [
        {
          "day_number": 1,
          "day_name": "Day 1",
          "meals": [
            {
              "meal_type": "breakfast",
              "selected_recipe": {
                "name": "Masala Dosa",
                "cuisine": "South Indian",
                "calories": 300,
                "protein": 12,
                "prep_time": 30,
                "cost_estimate": 80,
                "ingredients": "Rice, lentils, potatoes...",
                "recipe_link": "http://..."
              }
            }
          ]
        }
      ],
      "actual_daily_calories": 2180,
      "actual_daily_protein": 88,
      "estimated_daily_cost": 285
    }
  },
  "message": "Meal plan generated successfully"
}
```

## 🗄️ MongoDB Setup (Optional)

For user-based requests, ensure your MongoDB has a `users` collection:

```javascript
// Example user document
{
  "userId": "user123",
  "email": "user@example.com",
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
  "createdAt": "2025-01-01T12:00:00Z"
}
```

## 🧪 Testing

Test the API:
```bash
python test_frontend_api.py
```

## 📁 Project Structure

```
agents/
├── api/
│   ├── main.py          # FastAPI app
│   ├── models.py        # Pydantic models
│   └── services.py      # Business logic
├── agents/
│   └── meal_optimizer_agent.py  # AI agent
├── tools/
│   └── recipes_tool.py  # Recipe search tools
├── data/                # Generated datasets
├── setup_data.py        # Data preparation
├── start_api.py         # Server startup
├── test_frontend_api.py # API testing
└── requirements.txt     # Dependencies
```

## 🔧 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `MONGODB_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `MONGO_DB_NAME` | MongoDB database name | `meal_planner` |
| `GEMINI_MODEL` | Gemini model to use | `gemini-2.0-flash` |

## 🛠️ Troubleshooting

1. **MongoDB Connection Issues**: The API works without MongoDB, but user-based requests will fail
2. **Missing Dependencies**: Install `pymongo` and `motor` for MongoDB support
3. **Data Files Missing**: Run `setup_data.py` to generate required datasets
4. **API Key Issues**: Ensure `GEMINI_API_KEY` is set in your `.env` file