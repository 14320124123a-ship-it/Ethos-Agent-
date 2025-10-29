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
        print(f"\n{'='*60}")
        print(f"Testing: {description}")
        print(f"{'='*60}")
        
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
            
            # Print the full response for greeting tests since they should be short
            full_response = response_data.get('response', 'N/A')
            print(f"Response:")
            print(f"  {full_response}")
            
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
    """Main test function for greeting scenarios"""
    print("Greeting Handling Test for Ethos Agent")
    print("=" * 60)
    
    # Test various greeting scenarios
    test_scenarios = [
        # Simple single-word greetings
        ({
            "text": "Hi",
            "sender": "user_1"
        }, "Simple 'Hi' greeting"),
        
        ({
            "text": "Hello",
            "sender": "user_2"
        }, "Simple 'Hello' greeting"),
        
        ({
            "text": "Hey",
            "sender": "user_3"
        }, "Simple 'Hey' greeting"),
        
        ({
            "text": "Merhaba",
            "sender": "turkish_user_1"
        }, "Turkish 'Merhaba' greeting"),
        
        ({
            "text": "Selam",
            "sender": "turkish_user_2"
        }, "Turkish 'Selam' greeting"),
        
        # Multi-word greetings
        ({
            "text": "Good morning",
            "sender": "user_4"
        }, "Multi-word 'Good morning' greeting"),
        
        ({
            "text": "Good afternoon",
            "sender": "user_5"
        }, "Multi-word 'Good afternoon' greeting"),
        
        ({
            "text": "Günaydın",
            "sender": "turkish_user_3"
        }, "Turkish 'Günaydın' greeting"),
        
        ({
            "text": "İyi akşamlar",
            "sender": "turkish_user_4"
        }, "Turkish 'İyi akşamlar' greeting"),
        
        # Informal greetings
        ({
            "text": "Hi there",
            "sender": "user_6"
        }, "Informal 'Hi there' greeting"),
        
        ({
            "text": "Hello there",
            "sender": "user_7"
        }, "Informal 'Hello there' greeting"),
        
        ({
            "text": "Selamün aleyküm",
            "sender": "turkish_user_5"
        }, "Turkish informal 'Selamün aleyküm' greeting"),
        
        # Non-greetings (should get full ethical analysis)
        ({
            "text": "What are the ethical implications of AI?",
            "sender": "user_8"
        }, "Non-greeting ethical query"),
        
        ({
            "text": "How should I handle user data?",
            "sender": "developer_1"
        }, "Non-greeting privacy query")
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
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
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