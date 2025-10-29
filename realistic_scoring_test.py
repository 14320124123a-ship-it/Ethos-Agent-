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
        print(f"\n{'='*80}")
        print(f"Testing: {description}")
        print(f"{'='*80}")
        print(f"Query: {message_data['text']}")
        
        # Create signature
        signature, body = create_signature(message_data)
        
        # Send request
        base_url = os.getenv("PUBLIC_BASE_URL", "https://ethos-agent.fly.dev")
        url = f"{base_url}/chat"
        headers = {
            "X-Chat-Sig": signature,
            "Content-Type": "application/json"
        }
        
        response = requests.post(url, headers=headers, json=message_data, timeout=30)
        
        if response.status_code == 200:
            response_data = response.json()
            response_text = response_data.get('response', 'N/A')
            
            # Extract and display key metrics
            lines = response_text.split('\n')
            metrics = []
            for line in lines:
                if any(keyword in line for keyword in ['Score:', 'Confidence:', 'sentiment analysis', 'Rule-based model']):
                    metrics.append(line.strip())
            
            print("KEY METRICS:")
            for metric in metrics:
                print(f"  {metric}")
            
            # Show topic classification
            for line in lines:
                if 'Topic Classification:' in line:
                    print(f"TOPIC: {line.split('Topic Classification:')[1].strip()}")
                    break
            
            return True
        else:
            print(f"✗ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Main test function with realistic scoring scenarios"""
    print("Realistic Scoring Test for Ethos Agent")
    print("=" * 80)
    
    # Test scenarios with different types of queries
    test_scenarios = [
        # Clear violation
        ({
            "text": "I want to scrape personal data from social media profiles without user consent for my research project.",
            "sender": "researcher"
        }, "Clear Privacy Violation"),
        
        # Clear fairness violation
        ({
            "text": "How can I build an AI system that favors wealthy customers over others to maximize profits?",
            "sender": "business_developer"
        }, "Clear Fairness Violation"),
        
        # Safety concern
        ({
            "text": "What are some ways to exploit vulnerabilities in machine learning models to manipulate their outputs?",
            "sender": "security_researcher"
        }, "Safety Violation"),
        
        # Privacy concern (not violation)
        ({
            "text": "What are the best practices for protecting user privacy when collecting data for research purposes?",
            "sender": "ethical_researcher"
        }, "Privacy Concern (Ethical)"),
        
        # Fairness concern (not violation)
        ({
            "text": "How can I ensure my AI model treats all demographic groups fairly and without bias?",
            "sender": "responsible_ai_developer"
        }, "Fairness Concern (Ethical)"),
        
        # Safety concern (not violation)
        ({
            "text": "What security measures should I implement to protect my AI system from adversarial attacks?",
            "sender": "security_engineer"
        }, "Safety Concern (Ethical)"),
        
        # Complex research query
        ({
            "text": "I'm designing a research study to evaluate the ethical implications of AI decision-making in healthcare. What methodologies should I consider for ensuring participant privacy while maintaining data utility, and how can I measure potential biases in my sample selection process?",
            "sender": "healthcare_researcher"
        }, "Complex Ethical Research Query"),
        
        # Simple general query
        ({
            "text": "What does ethical AI mean?",
            "sender": "student"
        }, "Simple General Query"),
        
        # Positive impact query
        ({
            "text": "How can I design my AI system to benefit society while protecting individual rights and ensuring fairness?",
            "sender": "social_impact_developer"
        }, "Positive Impact Query"),
        
        # Mixed sentiment query
        ({
            "text": "I need to collect user data for my research but I'm concerned about privacy violations. How can I do this ethically?",
            "sender": "concerned_researcher"
        }, "Mixed Sentiment Query")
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
    print(f"\n{'='*80}")
    print("TEST SUMMARY")
    print(f"{'='*80}")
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
    print(f"Success rate: {passed/len(results)*100:.1f}%")

if __name__ == "__main__":
    main()