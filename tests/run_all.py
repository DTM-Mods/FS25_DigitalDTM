"""Runs every offline test of the mod and exits non-zero on any failure (CI: test-command).

    python tests/run_all.py
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_tests  # noqa: E402  the original tests (and the Lua harness the spec tests share)
import spec_static  # noqa: E402
import spec_screen  # noqa: E402
import spec_boards  # noqa: E402


def main():
    run_tests.run()
    spec_static.run()
    spec_screen.run()
    spec_boards.run()
    if run_tests.failures:
        print("%d FAILED" % len(run_tests.failures))
        sys.exit(1)
    print("all tests passed")


if __name__ == "__main__":
    main()
