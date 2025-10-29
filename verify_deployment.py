#!/usr/bin/env python3

import os
import sys

def verify_structure():
    required_files = [
        ".env.example",
        "Dockerfile",
        "README.md",
        "ethos_agent_bridge.py",
        "fly.toml",
        "requirements.txt",
        "src/",
        "src/agents/",
        "src/common/",
        "src/common/public_bridge.py"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(os.path.join(os.path.dirname(__file__), file)):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing required files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def verify_env_example():
    env_path = os.path.join(os.path.dirname(__file__), ".env.example")
    with open(env_path, "r") as f:
        content = f.read()
    
    required_vars = [
        "CHAT_PROTOCOL_SECRET",
        "PUBLIC_PORT",
        "PUBLIC_BASE_URL",
        "CHAT_PROTOCOL_PUBLIC_URL"
    ]
    
    missing_vars = []
    for var in required_vars:
        if var not in content:
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {missing_vars}")
        return False
    else:
        print("✅ All required environment variables present")
        return True

def verify_entrypoint():
    entrypoint_path = os.path.join(os.path.dirname(__file__), "ethos_agent_bridge.py")
    
    if not os.path.exists(entrypoint_path):
        print("❌ Main entrypoint file missing")
        return False
    
    with open(entrypoint_path, "r") as f:
        content = f.read()
    
    required_imports = [
        "from common.public_bridge import run_public_bridge"
    ]
    
    missing_imports = []
    for imp in required_imports:
        if imp not in content:
            missing_imports.append(imp)
    
    if missing_imports:
        print(f"❌ Missing required imports in entrypoint: {missing_imports}")
        return False
    else:
        print("✅ Main entrypoint file properly configured")
        return True

def verify_version():
    bridge_path = os.path.join(os.path.dirname(__file__), "src", "common", "public_bridge.py")
    
    if not os.path.exists(bridge_path):
        print("❌ Public bridge file missing")
        return False
    
    with open(bridge_path, "r") as f:
        content = f.read()
    
    if 'version="1.0.0"' in content:
        print("✅ Version correctly set to 1.0.0")
        return True
    else:
        print("❌ Version not set to 1.0.0")
        return False

def main():
    print("Ethos Agent Deployment Verification")
    print("=" * 40)
    
    checks = [
        verify_structure,
        verify_env_example,
        verify_entrypoint,
        verify_version
    ]
    
    all_passed = True
    for check in checks:
        if not check():
            all_passed = False
    
    print("\n" + "=" * 40)
    if all_passed:
        print("✅ All verification checks passed!")
        print("The repository is ready for production deployment.")
        return 0
    else:
        print("❌ Some verification checks failed!")
        print("Please review the issues above before deployment.")
        return 1

if __name__ == "__main__":
    sys.exit(main())