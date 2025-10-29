#!/usr/bin/env python3

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_metta_store():
    print("Testing MeTTa store...")
    
    try:
        from src.common.metta_store import MeTTaStore, METTA_AVAILABLE
        
        print(f"MeTTa available: {METTA_AVAILABLE}")
        
        store = MeTTaStore()
        
        store.assert_text("includes_sensitive_data", "This document contains personal information")
        store.assert_text("states_user_consent", "User has given consent for processing")
        
        sensitive_result = store.run_query("includes_sensitive_data")
        consent_result = store.run_query("states_user_consent")
        
        print(f"Sensitive data query result: {sensitive_result}")
        print(f"Consent query result: {consent_result}")
        
        digest = store.digest()
        print(f"Store digest: {digest}")
        
        violation = store.check_rule_violation("no_sensitive_without_consent", "This document contains personal information")
        print(f"Rule violation check: {violation}")
        
        print("MeTTa store test completed successfully!")
        return True
        
    except Exception as e:
        print(f"MeTTa store test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_metta_store()
    sys.exit(0 if success else 1)