#!/usr/bin/env python3
import hashlib
import hmac
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_signature_verification():
    # Get the secret
    secret_env = os.getenv("CHAT_PROTOCOL_SECRET", "")
    print(f"Secret loaded: {len(secret_env) > 0}")
    
    if not secret_env:
        print("CHAT_PROTOCOL_SECRET not found in environment variables")
        return
    
    secret = secret_env.encode()
    print(f"Secret length: {len(secret)}")
    
    # Test payload similar to what might be sent by Agentverse
    payload = {
        "text": "Hello, world!",
        "sender": "test_user"
    }
    
    # Create JSON body
    body = json.dumps(payload, separators=(',', ':'), sort_keys=True).encode()
    print(f"Body: {body.decode()}")
    
    # Create signature
    sig = hmac.new(secret, body, hashlib.sha256).hexdigest()
    print(f"Generated signature: {sig}")
    
    # Verify signature using the same method as in public_bridge.py
    computed = hmac.new(secret, body, hashlib.sha256).hexdigest()
    is_valid = hmac.compare_digest(sig, computed)
    print(f"Signature verification (same body): {is_valid}")
    
    # Test with slightly different body (missing sort_keys)
    body_no_sort = json.dumps(payload).encode()
    computed_no_sort = hmac.new(secret, body_no_sort, hashlib.sha256).hexdigest()
    is_valid_no_sort = hmac.compare_digest(sig, computed_no_sort)
    print(f"Signature verification (no sort_keys): {is_valid_no_sort}")
    
    # Test with different separators
    body_diff_sep = json.dumps(payload, separators=(", ", ": ")).encode()
    computed_diff_sep = hmac.new(secret, body_diff_sep, hashlib.sha256).hexdigest()
    is_valid_diff_sep = hmac.compare_digest(sig, computed_diff_sep)
    print(f"Signature verification (different separators): {is_valid_diff_sep}")

if __name__ == "__main__":
    test_signature_verification()