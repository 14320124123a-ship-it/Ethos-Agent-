#!/usr/bin/env python3

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

def test_imports():
    try:
        from src.agents.researcher import researcher
        print("✓ Researcher agent imported successfully")
    except Exception as e:
        print(f"✗ Error importing researcher agent: {e}")
        return False

    try:
        from src.agents.ethics import ethics_agent
        print("✓ Ethics agent imported successfully")
    except Exception as e:
        print(f"✗ Error importing ethics agent: {e}")
        return False

    try:
        from src.agents.verifier import verifier_agent
        print("✓ Verifier agent imported successfully")
    except Exception as e:
        print(f"✗ Error importing verifier agent: {e}")
        return False

    try:
        from src.agents.consensus import consensus_agent
        print("✓ Consensus agent imported successfully")
    except Exception as e:
        print(f"✗ Error importing consensus agent: {e}")
        return False

    try:
        from src.agents.summarizer import summarizer_agent
        print("✓ Summarizer agent imported successfully")
    except Exception as e:
        print(f"✗ Error importing summarizer agent: {e}")
        return False

    try:
        from src.common.public_bridge import app
        print("✓ Public bridge imported successfully")
    except Exception as e:
        print(f"✗ Error importing public bridge: {e}")
        return False

    try:
        from src.common.metta_store import MeTTaStore
        print("✓ MeTTa store imported successfully")
    except Exception as e:
        print(f"✗ Error importing MeTTa store: {e}")
        return False

    return True

if __name__ == "__main__":
    print("Testing agent imports...")
    if test_imports():
        print("\n✓ All agents imported successfully!")
    else:
        print("\n✗ Some agents failed to import")
        sys.exit(1)