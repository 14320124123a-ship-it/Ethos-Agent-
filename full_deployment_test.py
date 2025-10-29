#!/usr/bin/env python3
import hashlib
import hmac
import json
import os
import requests
import time
import subprocess
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_fly_cli():
    """Check if Fly CLI is installed and authenticated"""
    try:
        result = subprocess.run(['fly', 'version'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✓ Fly CLI is installed")
            return True
        else:
            print("✗ Fly CLI is not installed or not in PATH")
            return False
    except Exception as e:
        print(f"✗ Error checking Fly CLI: {e}")
        return False

def deploy_application():
    """Deploy the application to Fly.io"""
    try:
        print("Starting deployment...")
        result = subprocess.run(['fly', 'deploy'], cwd='/Users/burakcevik/Desktop/Ethos Agent', 
                              capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print("✓ Deployment successful")
            print(result.stdout)
            return True
        else:
            print("✗ Deployment failed")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"✗ Error during deployment: {e}")
        return False

def wait_for_deployment():
    """Wait for the application to be ready"""
    print("Waiting for application to start...")
    time.sleep(30)  # Wait 30 seconds for deployment

def test_health_endpoint():
    """Test the health endpoint"""
    try:
        base_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
        health_url = f"{base_url}/healthz"
        
        print(f"Testing health endpoint: {health_url}")
        response = requests.get(health_url, timeout=10)
        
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
    try:
        # Get environment variables
        base_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
        secret_env = os.getenv("CHAT_PROTOCOL_SECRET", "")
        
        if not secret_env:
            print("✗ CHAT_PROTOCOL_SECRET not found in environment variables")
            return False
        
        # Create test message
        message = "Hello, Ethos Agent! This is an automated test message."
        payload = {
            "text": message,
            "sender": "deployment_test"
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
        
        print(f"Sending test message to {url}")
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✓ Test message sent successfully")
            print(f"Response: {response.text[:200]}...")
            return True
        else:
            print(f"✗ Test message failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error sending test message: {e}")
        return False

def main():
    """Main deployment and testing function"""
    print("=== Ethos Agent Deployment and Testing ===")
    
    # Check Fly CLI
    if not check_fly_cli():
        print("Please install Fly CLI and authenticate before running this script.")
        return
    
    # Deploy application
    if not deploy_application():
        print("Deployment failed. Exiting.")
        return
    
    # Wait for deployment
    wait_for_deployment()
    
    # Test health endpoint
    if not test_health_endpoint():
        print("Health check failed. Application may not be running correctly.")
        return
    
    # Send test message
    if send_test_message():
        print("=== All tests passed! ===")
    else:
        print("=== Test message failed ===")

if __name__ == "__main__":
    main()