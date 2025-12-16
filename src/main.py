# src/main.py
import json
from typing import Dict, Any
from src.coordinator import CoordinatorAgent

class MultiAgentChatSystem:
    """Main chat system interface"""

    def __init__(self):
        self.coordinator = CoordinatorAgent()
        self.session_history = []

    def chat(self, user_input: str) -> Dict[str, Any]:
        """Process user input and return response"""
        print(f"\n{'='*60}")
        print(f"User Query: {user_input}")
        print(f"{'='*60}\n")

        # Process through coordinator
        response = self.coordinator.process_query(user_input)

        # Store in session history
        self.session_history.append({
            'query': user_input,
            'response': response['answer'],
            'session_id': response['session_id']
        })

        # Print agent trace
        print("\nAgent Collaboration Trace:")
        print("-" * 40)
        for i, agent_resp in enumerate(response.get('agent_trace', []), 1):
            print(f"{i}. {agent_resp.get('agent', 'Unknown')} (confidence: {agent_resp.get('confidence', 0):.2f})")
            print(f"   {agent_resp.get('findings', '')[:200]}...")
            print()

        print(f"\nFinal Answer:")
        print("-" * 40)
        print(response['answer'])

        if response.get('from_cache'):
            print("\n[Note: This response was retrieved from memory]")

        return response

    def run_interactive(self):
        """Run interactive chat session"""
        print("\n" + "="*60)
        print("Multi-Agent Chat System")
        print("Type 'quit' or 'exit' to end the session")
        print("="*60 + "\n")

        while True:
            try:
                user_input = input("\nYou: ").strip()
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\nSession ended. Goodbye!")
                    break
                if not user_input:
                    continue
                self.chat(user_input)

            except KeyboardInterrupt:
                print("\n\nSession interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\nError: {str(e)}")
                continue

    def run_test_scenario(self, scenario_name: str, queries: list):
        """Run a test scenario with multiple queries"""
        print(f"\n{'#'*60}")
        print(f"Running Test Scenario: {scenario_name}")
        print(f"{'#'*60}\n")

        results = []
        for query in queries:
            print(f"\n>>> Processing: {query}")
            result = self.chat(query)
            results.append(result)

        return results

def main():
    """Entry point for the chat system"""
    import sys
    system = MultiAgentChatSystem()

    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        from tests.test_scenarios import run_all_tests
        run_all_tests(system)
    else:
        system.run_interactive()

if __name__ == "__main__":
    main()
