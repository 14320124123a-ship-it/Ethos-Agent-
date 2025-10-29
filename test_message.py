#!/usr/bin/env python3
import hashlib
import hmac
import json
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_health_endpoint():
    """Test the health endpoint"""
    try:
        base_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
        health_url = f"{base_url}/healthz"
        
        print(f"Testing health endpoint: {health_url}")
        response = requests.get(health_url, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✓ Health check passed")
            return True
        else:
            print(f"✗ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error testing health endpoint: {e}")
        return False

def send_test_message():
    """Send a test message to the chat endpoint"""
    # Get environment variables
    base_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
    secret_env = os.getenv("CHAT_PROTOCOL_SECRET", "")
    
    if not secret_env:
        print("CHAT_PROTOCOL_SECRET not found in environment variables")
        return False
    
    # Create test message
    message = "Hello, Ethos Agent! This is a test message."
    payload = {
        "text": message,
        "sender": "test_user"
    }
    
    # Create signature
    secret = secret_env.encode()
    body = json.dumps(payload, separators=(',', ':'), sort_keys=True).encode()
    signature = hmac.new(secret, body, hashlib.sha256).hexdigest()
    
    # Send request
    url = f"{base_url}/chat"
    headers = {
        "X-Chat-Sig": signature,
        "Content-Type": "application/json"
    }
    
    print(f"Sending message to {url}")
    print(f"Message: {message}")
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✓ Message sent successfully")
            print(f"Response: {response.text}")
            return True
        else:
            print(f"✗ Message failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"Error sending message: {e}")
        return False

def main():
    """Main test function"""
    print("=== Testing Ethos Agent ===")
    
    # Test health endpoint first
    if not test_health_endpoint():
        print("Health check failed. Exiting.")
        return
    
    # Send test message
    print("\n--- Sending Test Message ---")
    send_test_message()

if __name__ == "__main__":
    main()