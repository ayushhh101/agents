#!/usr/bin/env python3
"""
Simple script to test MongoDB connectivity
"""
import os
from pymongo import MongoClient
import certifi
from pprint import pprint
import uuid

def main():
    """Test MongoDB connection"""
    # Load MongoDB URL from .env file manually
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    mongodb_url = None
    with open(env_path, 'r') as f:
        for line in f:
            if line.startswith('MONGODB_URL='):
                mongodb_url = line.strip().split('=', 1)[1]
                break
    
    if not mongodb_url:
        print("❌ No MongoDB URL found in .env file")
        return
    
    print(f"🔌 Testing MongoDB connection...")
    
    try:
        # Connect with SSL certificates
        client = MongoClient(
            mongodb_url,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=5000  # 5 second timeout
        )
        
        # Test connection with ping
        client.admin.command('ping')
        print("✅ Connected to MongoDB!")
        
        # Get database name from URL or use default
        db_name = "meal_planner"
        db = client[db_name]
        print(f"📦 Using database: {db_name}")
        
        # Insert a test document
        test_doc = {
            "id": f"test_{uuid.uuid4().hex[:8]}",
            "name": "MongoDB Test",
            "success": True,
            "timestamp": "2025-09-21T00:00:00.000Z"
        }
        
        result = db.test_collection.insert_one(test_doc)
        print("✅ Test document inserted!")
        print(f"📝 Document ID: {result.inserted_id}")
        
        # Retrieve the document
        found = db.test_collection.find_one({"_id": result.inserted_id})
        print("\n📄 Retrieved test document:")
        pprint(found)
        
        print("\n✅ MongoDB connection test PASSED!")
        print("You can use this connection string in your application.")
        
    except Exception as e:
        print(f"❌ MongoDB connection failed: {str(e)}")
        print("\n💡 Try the following:")
        print("1. Check your MongoDB Atlas username and password")
        print("2. Ensure your IP is whitelisted in MongoDB Atlas")
        print("3. Check your network connection")
        print("4. Verify MongoDB Atlas cluster is running")

if __name__ == "__main__":
    main()