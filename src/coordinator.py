# src/coordinator.py
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
from src.agents import ResearchAgent, AnalysisAgent, MemoryAgent, AgentResponse
from src.memory_system import EnhancedMemorySystem

@dataclass
class Task:
    description: str
    agent_type: str
    dependencies: List[str]
    status: str = "pending"
    result: Optional[str] = None
    confidence: float = 0.0

class CoordinatorAgent:
    """Manager agent that orchestrates worker agents"""

    def __init__(self):
        self.memory_system = EnhancedMemorySystem()

        # Initialize agents
        self.research_agent = ResearchAgent(self.memory_system)
        self.analysis_agent = AnalysisAgent(self.memory_system)
        self.memory_agent = MemoryAgent(self.memory_system)

        # Task queue and state
        self.tasks: List[Task] = []
        self.conversation_context: List[Dict[str, Any]] = []
        self.global_state = {
            'current_session': None,
            'agent_performance': {},
            'error_count': 0
        }

        # Logging
        self.logs: List[str] = []

    def process_query(self, user_query: str) -> Dict[str, Any]:
        """Main entry point for processing user queries"""
        self._log(f"Received query: {user_query}")

        # Check memory for similar queries first
        similar = self._check_similar_queries(user_query)
        if similar and similar['confidence'] > 0.7:
            self._log(f"Found similar past query with confidence {similar['confidence']}")
            return self._format_response(
                query=user_query,
                final_answer=similar['response'],
                agent_trace=similar['trace'],
                from_cache=True
            )

        # Analyze complexity and plan tasks
        tasks = self._plan_tasks(user_query)
        self._log(f"Planned {len(tasks)} tasks: {[t.agent_type for t in tasks]}")

        # Make planned tasks visible to coordinator (used for dependency checking)
        self.tasks = tasks

        # Execute tasks in order
        agent_responses: List[Dict[str, Any]] = []
        all_tasks_completed = True

        for task in self.tasks:
            try:
                self._log(f"Executing task: {task.description} with {task.agent_type}")

                # Check dependencies
                if task.dependencies:
                    deps_met = True
                    for dep_desc in task.dependencies:
                        dep_task = next((t for t in self.tasks if t.description == dep_desc), None)
                        if dep_task is None or dep_task.status != "completed":
                            deps_met = False
                            break
                    if not deps_met:
                        self._log(f"Dependencies not met for {task.description}")
                        continue

                # Execute task with appropriate agent
                response, confidence = self._execute_with_agent(task, user_query)

                # Update task status
                task.status = "completed"
                task.result = response.findings
                task.confidence = confidence

                # Store agent state
                self.memory_system.store_agent_state(
                    agent_name=task.agent_type,
                    task_description=task.description,
                    input_data=user_query,
                    output_data=response.findings,
                    confidence=confidence
                )

                agent_responses.append({
                    'agent': response.agent,
                    'findings': response.findings,
                    'confidence': response.confidence,
                    'metadata': response.metadata
                })

                # Update context for next tasks
                self.conversation_context.append({
                    'agent': response.agent,
                    'content': (response.findings[:200] + "...") if response.findings else ""
                })

            except Exception as e:
                self._log(f"Error in task {task.description}: {str(e)}")
                task.status = "failed"
                self.global_state['error_count'] += 1
                all_tasks_completed = False

                # Fallback strategy
                fallback_response = self._fallback_strategy(task, str(e))
                agent_responses.append(fallback_response)

        # Synthesize final answer
        final_answer = self._synthesize_results(agent_responses, user_query)

        # Store conversation in memory
        session_id = self.memory_system.store_conversation(
            user_query=user_query,
            agent_responses=agent_responses,
            metadata={
                'topic': self._extract_topic(user_query),
                'tasks_completed': len([t for t in self.tasks if t.status == "completed"]),
                'total_tasks': len(self.tasks)
            }
        )

        # Update global state
        self.global_state['current_session'] = session_id

        return self._format_response(
            query=user_query,
            final_answer=final_answer,
            agent_trace=agent_responses,
            session_id=session_id
        )

    def _plan_tasks(self, query: str) -> List[Task]:
        """Analyze query complexity and plan agent tasks"""
        query_lower = query.lower()
        tasks: List[Task] = []

        memory_keywords = ['discuss', 'learn', 'earlier', 'previous', 'before', 'past']
        if any(keyword in query_lower for keyword in memory_keywords):
            tasks.append(Task(
                description="Retrieve past discussions",
                agent_type="MemoryAgent",
                dependencies=[]
            ))
            return tasks

        research_keywords = ['find', 'search', 'research', 'information about', 'what are', 'recent papers']
        if any(keyword in query_lower for keyword in research_keywords):
            tasks.append(Task(
                description=f"Research: {self._extract_topic(query)}",
                agent_type="ResearchAgent",
                dependencies=[]
            ))

        analysis_keywords = ['analyze', 'compare', 'evaluate', 'which is better', 'effectiveness', 'efficiency', 'trade-off', 'tradeoff']
        if any(keyword in query_lower for keyword in analysis_keywords):
            dependencies = []
            if tasks:
                dependencies = [tasks[0].description]
            tasks.append(Task(
                description=f"Analyze: {self._extract_analysis_aspect(query)}",
                agent_type="AnalysisAgent",
                dependencies=dependencies
            ))

        if not tasks:
            tasks.append(Task(
                description=f"General research: {query}",
                agent_type="ResearchAgent",
                dependencies=[]
            ))

        return tasks

    def _execute_with_agent(self, task: Task, original_query: str) -> Tuple[AgentResponse, float]:
        """Execute task with the appropriate agent"""
        if task.agent_type == "ResearchAgent":
            return self.research_agent.research(task.description, original_query)

        elif task.agent_type == "AnalysisAgent":
            context = ""
            research_tasks = [t for t in self.tasks if t.agent_type == "ResearchAgent" and t.status == "completed"]
            if research_tasks:
                context = research_tasks[-1].result or ""
            return self.analysis_agent.analyze(context, task.description)

        elif task.agent_type == "MemoryAgent":
            return self.memory_agent.query_memory(original_query)

        else:
            raise ValueError(f"Unknown agent type: {task.agent_type}")

    def _synthesize_results(self, agent_responses: List[Dict[str, Any]], original_query: str) -> str:
        """Synthesize results from multiple agents into a coherent answer"""
        if not agent_responses:
            return "I couldn't process your query. Please try again with more specific information."

        if len(agent_responses) == 1:
            resp = agent_responses[0]
            return f"Based on my analysis:\n\n{resp.get('findings', '')}"

        synthesis = f"Answer to: {original_query}\n\n"
        synthesis += "=" * 50 + "\n\n"

        for i, resp in enumerate(agent_responses, 1):
            synthesis += f"Step {i} ({resp.get('agent', 'Unknown')}):\n"
            synthesis += resp.get('findings', '') + "\n\n"
            synthesis += "-" * 30 + "\n\n"

        synthesis += "Summary:\nBased on the collaborative analysis, here are the key findings..."
        return synthesis

    def _check_similar_queries(self, query: str) -> Optional[Dict[str, Any]]:
        """Check if similar query was processed before"""
        similar = self.memory_system.find_similar_conversations(query)
        if similar:
            best_match = max(similar, key=lambda x: x.get('similarity', 0))
            conversations = self.memory_system.get_conversation_history(best_match['session_id'])
            if conversations:
                conv = conversations[0]
                return {
                    'response': conv.agent_responses[-1].get('findings', '') if conv.agent_responses else '',
                    'trace': conv.agent_responses,
                    'confidence': best_match.get('similarity', 0.5)
                }
        return None

    def _extract_topic(self, query: str) -> str:
        topics = ['neural networks', 'optimization', 'transformer', 'reinforcement learning',
                  'machine learning', 'deep learning', 'algorithms']
        for topic in topics:
            if topic in query.lower():
                return topic
        return 'general'

    def _extract_analysis_aspect(self, query: str) -> str:
        if 'compare' in query.lower():
            return 'comparison'
        elif 'efficiency' in query.lower():
            return 'computational efficiency'
        elif 'trade-off' in query.lower() or 'tradeoff' in query.lower():
            return 'trade-offs'
        else:
            return 'general analysis'

    def _fallback_strategy(self, task: Task, error: str) -> Dict[str, Any]:
        return {
            'agent': 'Coordinator',
            'findings': f"Could not complete {task.description}. Error: {error}. Please try rephrasing your query.",
            'confidence': 0.3,
            'metadata': {'fallback': True, 'error': error}
        }

    def _format_response(self, query: str, final_answer: str,
                        agent_trace: List[Dict[str, Any]],
                        session_id: Optional[str] = None,
                        from_cache: bool = False) -> Dict[str, Any]:
        return {
            'query': query,
            'answer': final_answer,
            'session_id': session_id,
            'agent_trace': agent_trace,
            'from_cache': from_cache,
            'timestamp': datetime.now().isoformat(),
            'system_state': {
                'errors': self.global_state['error_count'],
                'context_length': len(self.conversation_context)
            }
        }

    def _log(self, message: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.logs.append(log_entry)
        print(log_entry)

    def get_system_logs(self, last_n: int = 10):
        return self.logs[-last_n:] if self.logs else []
