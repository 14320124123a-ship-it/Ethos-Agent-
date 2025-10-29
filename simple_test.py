#!/usr/bin/env python3
import urllib.request
import urllib.error
import json

def test_health_endpoint():
    """Test the health endpoint with urllib"""
    url = "https://ethos-agent.fly.dev/healthz"
    
    try:
        print(f"Testing health endpoint: {url}")
        request = urllib.request.Request(url, method='GET')
        response = urllib.request.urlopen(request, timeout=10)
        
        print(f"Status Code: {response.getcode()}")
        content = response.read().decode('utf-8')
        print(f"Response: {content}")
        
        if response.getcode() == 200:
            print("✓ Health check passed")
            return True
        else:
            print(f"✗ Health check failed with status {response.getcode()}")
            return False
    except urllib.error.HTTPError as e:
        print(f"✗ HTTP Error: {e.code} - {e.reason}")
        if e.code == 405:
            print("This might be due to incorrect HTTP method")
        try:
            content = e.read().decode('utf-8')
            print(f"Error content: {content}")
        except:
            pass
        return False
    except Exception as e:
        print(f"✗ Error testing health endpoint: {e}")
        return False

if __name__ == "__main__":
    test_health_endpoint()