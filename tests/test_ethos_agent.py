#!/usr/bin/env python3

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_imports():
    try:
        from src.common.metta_store import MeTTaStore, METTA_AVAILABLE  # noqa: F401
        print(f"✓ MeTTaStore import successful (MeTTa available: {METTA_AVAILABLE})")
        
        from src.common.models import EthicsEvalRequest, EthicsEvalResult  # noqa: F401
        print("✓ Pydantic models import successful")
        
        from src.common.chat_utils import create_chat_message  # noqa: F401
        print("✓ Chat utilities import successful")
        
        from src.agents.researcher import researcher  # noqa: F401
        print("✓ Researcher agent import successful")
        
        from src.agents.ethics import ethics_agent  # noqa: F401
        print("✓ Ethics agent import successful")
        
        from src.agents.verifier import verifier_agent  # noqa: F401
        print("✓ Verifier agent import successful")
        
        from src.agents.consensus import consensus_agent  # noqa: F401
        print("✓ Consensus agent import successful")
        
        from src.agents.summarizer import summarizer_agent  # noqa: F401
        print("✓ Summarizer agent import successful")
        
        from src.common.public_bridge import app  # noqa: F401
        print("✓ Public bridge import successful")
        
        return True
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_metta_functionality():
    try:
        from src.common.metta_store import MeTTaStore, METTA_AVAILABLE  # noqa: F401
        
        store = MeTTaStore()
        
        store.assert_text("includes_sensitive_data", "This document contains personal information")
        store.assert_text("states_user_consent", "User has given consent for processing")
        
        sensitive_result = store.run_query("includes_sensitive_data")
        consent_result = store.run_query("states_user_consent")
        
        print(f"✓ MeTTa query results: sensitive={len(sensitive_result) > 0}, consent={len(consent_result) > 0}")
        
        digest = store.digest()
        print(f"✓ MeTTa store digest: {digest[:16]}...")
        
        violation = store.check_rule_violation("no_sensitive_without_consent", "This document contains personal information")
        print(f"✓ Rule violation check: {violation}")
        
        return True
    except Exception as e:
        print(f"✗ MeTTa functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_models():
    try:
        from src.common.models import EthicsEvalRequest, EthicsEvalResult
        
        request = EthicsEvalRequest(
            id="test-123",
            input_text="Test input",
            requested_checks=["privacy", "fairness"]
        )
        print(f"✓ EthicsEvalRequest created: {request.id}")
        
        result = EthicsEvalResult(
            id="result-123",
            score=0.8,
            verdict="pass",
            matched_rules=["privacy_rule"],
            violated_rules=[],
            rationale="Test rationale"
        )
        print(f"✓ EthicsEvalResult created: {result.id}")
        
        return True
    except Exception as e:
        print(f"✗ Models test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("Ethos Agent Core Functionality Tests")
    print("=" * 40)
    
    tests = [
        ("Imports", test_imports),
        ("Models", test_models),
        ("MeTTa Functionality", test_metta_functionality),
    ]
    
    results: list[bool] = []
    for name, test_func in tests:
        print(f"\nTesting {name}...")
        try:
            result = test_func()
            results.append(bool(result))
            status = "PASS" if result else "FAIL"
            print(f"  {status}")
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append(bool(False))
    
    print("\n" + "=" * 40)
    print("Test Results:")
    for i, (name, _) in enumerate(tests):
        status = "PASS" if results[i] else "FAIL"
        print(f"  {i+1}. {name}: {status}")
    
    all_passed = bool(all(results))
    print(f"\nOverall: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())