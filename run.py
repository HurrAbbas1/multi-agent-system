#!/usr/bin/env python3
"""
Main entry point for the Multi-Agent Chat System
"""
import sys
import os

# add project root to path so we can import the package
sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # project root

from src.main import MultiAgentChatSystem

def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test":
            from tests.test_scenarios import run_all_tests
            run_all_tests()
        elif sys.argv[1] == "--help":
            print("Usage:")
            print("  python run.py              # Interactive mode")
            print("  python run.py --test       # Run test scenarios")
            print("  python run.py --help       # Show this help")
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Use --help for usage information")
    else:
        system = MultiAgentChatSystem()
        system.run_interactive()

if __name__ == "__main__":
    main()
