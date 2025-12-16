#!/usr/bin/env python3
"""
Script to generate output files for test scenarios
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.main import MultiAgentChatSystem
from contextlib import redirect_stdout

def generate_outputs():
    """Generate output files for all test scenarios"""
    os.makedirs('outputs', exist_ok=True)
    scenarios = [
        ("simple_query", ["What are the main types of neural networks?"]),
        ("complex_query", ["Research transformer architectures, analyze their computational efficiency, and summarize key trade-offs."]),
        ("memory_test", ["What are the main types of neural networks?", "What did we discuss about neural networks earlier?"]),
        ("multi_step", ["Find recent papers on reinforcement learning, analyze their methodologies, and identify common challenges."]),
        ("collaborative", ["Compare two machine-learning approaches and recommend which is better for our use case."])
    ]

    for scenario_name, queries in scenarios:
        print(f"Generating output for: {scenario_name}")
        system = MultiAgentChatSystem()
        output_file = f"outputs/{scenario_name}.txt"
        with open(output_file, 'w') as f:
            with redirect_stdout(f):
                print(f"Multi-Agent Chat System - Test Scenario: {scenario_name}")
                print("="*70 + "\n")
                for i, query in enumerate(queries, 1):
                    print(f"\nQuery {i}: {query}")
                    print("-"*50)
                    response = system.chat(query)
                    print("\n" + "="*70)
        print(f"  -> Saved to {output_file}")

    print("\nAll outputs generated successfully!")

if __name__ == "__main__":
    generate_outputs()
