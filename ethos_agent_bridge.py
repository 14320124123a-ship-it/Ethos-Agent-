#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from dotenv import load_dotenv
load_dotenv()

from common.public_bridge import run_public_bridge

if __name__ == "__main__":
    run_public_bridge()