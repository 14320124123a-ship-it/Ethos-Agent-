#!/usr/bin/env python3
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from common.public_bridge import app

def test_app_routes():
    """Test that the app has the expected routes"""
    print("Testing FastAPI app routes...")
    
    # Get all routes
    routes = []
    for route in app.routes:
        routes.append(f"{route.methods} {route.path}")
    
    print("Available routes:")
    for route in routes:
        print(f"  {route}")
    
    # Check if healthz route exists
    healthz_route = None
    for route in app.routes:
        if route.path == "/healthz" and "GET" in route.methods:
            healthz_route = route
            break
    
    if healthz_route:
        print("✓ Healthz route found")
        return True
    else:
        print("✗ Healthz route not found")
        return False

if __name__ == "__main__":
    test_app_routes()