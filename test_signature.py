#!/usr/bin/env python3
import hashlib
import hmac
import json
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get the secret
secret_env = os.getenv("CHAT_PROTOCOL_SECRET", "")
print(f"Secret loaded: {len(secret_env) > 0}")

if secret_env:
    secret = secret_env.encode()
    print(f"Secret length: {len(secret)}")
    
    # Test payload
    payload = {"text": "Hello, world!"}
    body = json.dumps(payload).encode()
    
    # Create signature
    sig = hmac.new(secret, body, hashlib.sha256).hexdigest()
    print(f"Generated signature: {sig[:20]}...")
    
    # Verify signature
    computed = hmac.new(secret, body, hashlib.sha256).hexdigest()
    is_valid = hmac.compare_digest(sig, computed)
    print(f"Signature verification: {is_valid}")
else:
    print("No secret found in environment variables")

# Use the correct secret
secret = "4af086a16699d8b1d0d8f581102e5e0d0df48c60165ad4e757ad073010b5560b"

# Test data in Agentverse format
test_data = {
    "id": "test-message-123",
    "sender": "Agentverse Test",
    "content": [
        {
            "type": "text",
            "text": "Hello, Ethos Agent! This is a test message from Agentverse."
        }
    ]
}

# Try multiple canonicalization methods that Agentverse might be using
canonical_methods = [
    lambda: json.dumps(test_data, separators=(',', ':'), sort_keys=True),  # Standard compact
    lambda: json.dumps(test_data, separators=(", ", ": "), sort_keys=True),  # Agentverse spacing
    lambda: json.dumps(test_data, separators=(',', ':')),  # Without sort_keys
    lambda: json.dumps(test_data, separators=(", ", ": ")),  # Agentverse spacing without sort_keys
    lambda: json.dumps(test_data, sort_keys=True),  # Standard with spaces
    lambda: json.dumps(test_data),  # Default formatting
]

signatures = []
for i, method in enumerate(canonical_methods):
    try:
        canonical_json = method()
        signature = hmac.new(
            secret.encode('utf-8'),
            canonical_json.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        signatures.append((i, canonical_json, signature))
        print(f"Method {i}: {signature}")
        print(f"  Canonical: {canonical_json}")
    except Exception as e:
        print(f"Method {i} failed: {e}")

# Send request with the most likely signature (method 1 - Agentverse spacing)
canonical_json = canonical_methods[1]()
signature = signatures[1][2]

print(f"\nUsing signature from method 1 (Agentverse spacing):")
print(f"Canonical JSON: {canonical_json}")
print(f"Generated signature: {signature}")

# Send request with signature
url = "https://ethos-agent.fly.dev/chat"
headers = {
    "Content-Type": "application/json",
    "X-ChatProtocol-Signature": signature
}

response = requests.post(url, headers=headers, json=test_data)
print(f"Response status: {response.status_code}")
print(f"Response body: {response.text}")