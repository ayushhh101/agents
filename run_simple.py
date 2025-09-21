"""
Simple API starter that just launches the FastAPI app
"""
import uvicorn

if __name__ == "__main__":
    print("⚡ Starting FastAPI Server...")
    print("📊 API Documentation: http://localhost:8000/docs")
    print("📝 MongoDB Endpoint: http://localhost:8000/api/meal-plan/mongodb")
    print("🔄 Health Check: http://localhost:8000/health")
    print("\n🚀 Server starting...\n")
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disable reload to avoid multiprocessing issues
        log_level="info"
    )