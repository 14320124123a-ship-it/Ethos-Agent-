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
            # Show first 300 characters of response
            response_text = response_data.get('response', 'N/A')
            print(f"Response: {response_text[:300]}{'...' if len(response_text) > 300 else ''}")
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
    """Main test function with realistic scenarios"""
    print("Realistic Ethos Agent Testing")
    print("=" * 60)
    
    # Test scenarios with different keywords
    test_scenarios = [
        # Privacy keyword
        ({
            "text": "How can I protect user privacy in my machine learning research?",
            "sender": "ml_researcher"
        }, "Privacy protection query"),
        
        # Bias keyword
        ({
            "text": "What methods can I use to detect bias in my dataset?",
            "sender": "data_scientist"
        }, "Bias detection query"),
        
        # Research keyword
        ({
            "text": "I'm starting a new research project on ethical AI. Where should I begin?",
            "sender": "phd_student"
        }, "Research guidance query"),
        
        # AI keyword
        ({
            "text": "What are the key ethical considerations when developing AI systems?",
            "sender": "ai_engineer"
        }, "AI ethics query"),
        
        # Ethics keyword
        ({
            "text": "How do I ensure my research follows proper ethical guidelines?",
            "sender": "research_assistant"
        }, "Research ethics query"),
        
        # Data keyword
        ({
            "text": "What are best practices for managing research data?",
            "sender": "research_lead"
        }, "Data management query"),
        
        # General query (should get default response)
        ({
            "text": "Can you help me understand ethical AI principles?",
            "sender": "curious_user"
        }, "General ethical AI query"),
        
        # Another general query
        ({
            "text": "What's the best way to approach AI research ethically?",
            "sender": "new_researcher"
        }, "Ethical research approach query")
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