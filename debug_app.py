#!/usr/bin/env python3
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.common.public_bridge import app
import uvicorn

def debug_app():
    """Run the app in debug mode"""
    print("Starting app in debug mode...")
    print("Available routes:")
    for route in app.routes:
        if hasattr(route, 'methods') and hasattr(route, 'path'):
            print(f"  {route.methods} {route.path}")
        else:
            print(f"  Unknown route type: {type(route)}")
    
    # Run with debug settings
    uvicorn.run(
        "src.common.public_bridge:app",
        host="0.0.0.0",
        port=8080,
        reload=False,
        log_level="debug"
    )

if __name__ == "__main__":
    debug_app()