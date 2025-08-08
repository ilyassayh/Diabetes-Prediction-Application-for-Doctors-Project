#!/usr/bin/env python3
"""
Startup script for DiabetoWeb application
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    # Configuration
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "True").lower() == "true"
    
    print("🚀 Starting DiabetoWeb Application...")
    print(f"📍 Server will be available at: http://{host}:{port}")
    print("📝 Make sure you have:")
    print("   - PostgreSQL database running")
    print("   - .env file configured")
    print("   - best_xgboost_model.pkl file present")
    print("\n" + "="*50)
    
    # Start the server
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    ) 