#!/usr/bin/env python3
"""Run tests without pytest: python3 tests/run_tests.py"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_tools  # noqa: E402

failed = 0
for name in sorted(dir(test_tools)):
    if name.startswith("test_"):
        try:
            getattr(test_tools, name)()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
print(f"{'ALL PASS' if failed == 0 else str(failed) + ' FAILED'}")
sys.exit(1 if failed else 0)
