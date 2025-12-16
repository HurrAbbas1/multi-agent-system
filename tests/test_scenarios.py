# tests/test_scenarios.py
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.main import MultiAgentChatSystem

def run_all_tests(system=None):
    """Run all test scenarios"""
    if system is None:
        system = MultiAgentChatSystem()

    # Test 1: Simple Query
    print("\n" + "="*60)
    print("TEST 1: Simple Query")
    print("="*60)
    system.run_test_scenario(
        "Simple Query",
        ["What are the main types of neural networks?"]
    )

    # Test 2: Complex Query
    print("\n" + "="*60)
    print("TEST 2: Complex Query")
    print("="*60)
    system.run_test_scenario(
        "Complex Query",
        ["Research transformer architectures, analyze their computational efficiency, and summarize key trade-offs."]
    )

    # Test 3: Memory Test
    print("\n" + "="*60)
    print("TEST 3: Memory Test")
    print("="*60)
    system.run_test_scenario(
        "Memory Test",
        [
            "What are the main types of neural networks?",
            "What did we discuss about neural networks earlier?"
        ]
    )

    # Test 4: Multi-step Query
    print("\n" + "="*60)
    print("TEST 4: Multi-step Query")
    print("="*60)
    system.run_test_scenario(
        "Multi-step Query",
        ["Find recent papers on reinforcement learning, analyze their methodologies, and identify common challenges."]
    )

    # Test 5: Collaborative Query
    print("\n" + "="*60)
    print("TEST 5: Collaborative Query")
    print("="*60)
    system.run_test_scenario(
        "Collaborative Query",
        ["Compare two machine-learning approaches and recommend which is better for our use case."]
    )

    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60)

if __name__ == "__main__":
    run_all_tests()
