import requests
import json
import sys

def test_mongodb_endpoint():
    """Test the MongoDB endpoint"""
    
    # Test the MongoDB endpoint
    url = "http://localhost:8000/api/meal-plan/mongodb"
    
    # Your test payload
    payload = {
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
    
    print("🧪 Testing MongoDB endpoint...")
    print(f"URL: {url}")
    print("-" * 50)
    
    try:
        # First, test if server is responding
        print("Testing server health...")
        health_response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"Health check: {health_response.status_code}")
        
        if health_response.status_code != 200:
            print("❌ Server not responding properly")
            return
            
        # Test the MongoDB endpoint
        print("Testing MongoDB endpoint...")
        response = requests.post(url, json=payload, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Success!")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"❌ Error Response: {response.text}")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Is it running on http://localhost:8000?")
    except requests.exceptions.Timeout:
        print("❌ Request timed out. Server might be processing...")
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    test_mongodb_endpoint()