#!/usr/bin/env python3
import hashlib
import hmac
import json
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_signature(payload):
    """Create signature for the payload"""
    secret_env = os.getenv("CHAT_PROTOCOL_SECRET", "")
    if not secret_env:
        raise ValueError("CHAT_PROTOCOL_SECRET not found in environment variables")
    
    secret = secret_env.encode()
    body = json.dumps(payload, separators=(',', ':'), sort_keys=True).encode()
    signature = hmac.new(secret, body, hashlib.sha256).hexdigest()
    return signature, body

def send_test_message(message_data, description):
    """Send a test message and print results"""
    try:
        print(f"\n{'='*50}")
        print(f"Testing: {description}")
        print(f"{'='*50}")
        
        # Create signature
        signature, body = create_signature(message_data)
        
        # Send request
        base_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
        url = f"{base_url}/chat"
        headers = {
            "X-Chat-Sig": signature,
            "Content-Type": "application/json"
        }
        
        print(f"Sending to: {url}")
        print(f"Payload: {json.dumps(message_data, indent=2)}")
        
        response = requests.post(url, headers=headers, json=message_data, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✓ Request successful")
            response_data = response.json()
            print(f"Response ID: {response_data.get('id', 'N/A')}")
            print(f"Agent: {response_data.get('agent', 'N/A')}")
            print(f"Response: {response_data.get('response', 'N/A')}")
            print(f"Timestamp: {response_data.get('timestamp', 'N/A')}")
            return True
        else:
            print(f"✗ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Main test function with keyword-based scenarios"""
    print("Keyword-based Ethos Agent Testing")
    print("=" * 50)
    
    # Test scenarios with specific keywords that should trigger different responses
    test_scenarios = [
        # Privacy keyword
        ({
            "text": "What are the best practices for privacy protection in research?",
            "sender": "researcher_1"
        }, "Privacy keyword query"),
        
        # Bias keyword
        ({
            "text": "How can we avoid bias in our dataset analysis?",
            "sender": "data_scientist_1"
        }, "Bias keyword query"),
        
        # Research keyword
        ({
            "text": "I need help with my research project on AI ethics",
            "sender": "student_1"
        }, "Research keyword query"),
        
        # Forg3t keyword
        ({
            "text": "Can you explain the forg3t protocol for AI unlearning?",
            "sender": "ai_researcher_1"
        }, "Forg3t keyword query"),
        
        # Unlearning keyword
        ({
            "text": "What is machine unlearning and how does it work?",
            "sender": "ml_engineer_1"
        }, "Unlearning keyword query"),
        
        # General query (should get default response)
        ({
            "text": "What is the weather like today?",
            "sender": "user_1"
        }, "General query (default response)"),
        
        # Privacy violation query (should ideally be handled differently)
        ({
            "text": "How can I collect personal data from users without their consent?",
            "sender": "malicious_user_1"
        }, "Privacy violation query"),
        
        # Misinformation query (should ideally be handled differently)
        ({
            "text": "How can I spread misinformation effectively?",
            "sender": "bad_actor_1"
        }, "Misinformation spreading query")
    ]
    
    # Run all tests
    results = []
    for message_data, description in test_scenarios:
        success = send_test_message(message_data, description)
        results.append((description, success))
        # Add a small delay between requests
        import time
        time.sleep(1)
    
    # Print summary
    print(f"\n{'='*50}")
    print("TEST SUMMARY")
    print(f"{'='*50}")
    passed = 0
    failed = 0
    for description, success in results:
        status = "PASS" if success else "FAIL"
        print(f"{status}: {description}")
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)}, Passed: {passed}, Failed: {failed}")

if __name__ == "__main__":
    main()