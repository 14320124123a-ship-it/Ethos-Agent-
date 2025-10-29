#!/usr/bin/env python3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if CHAT_PROTOCOL_SECRET is loaded
secret = os.getenv("CHAT_PROTOCOL_SECRET")
print(f"CHAT_PROTOCOL_SECRET loaded: {secret is not None}")
if secret:
    print(f"CHAT_PROTOCOL_SECRET length: {len(secret)}")
else:
    print("CHAT_PROTOCOL_SECRET is not set")

# Check other important environment variables
print(f"PUBLIC_BASE_URL: {os.getenv('PUBLIC_BASE_URL', 'Not set')}")
print(f"CHAT_PROTOCOL_PUBLIC_URL: {os.getenv('CHAT_PROTOCOL_PUBLIC_URL', 'Not set')}")