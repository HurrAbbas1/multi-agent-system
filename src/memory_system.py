# src/memory_system.py
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass
import json
from src.vector_store import SimpleVectorStore, MemoryRecord

@dataclass
class ConversationRecord:
    session_id: str
    user_query: str
    agent_responses: List[Dict[str, Any]]
    timestamp: datetime
    metadata: Dict[str, Any]

@dataclass
class AgentState:
    agent_name: str
    task_description: str
    input_data: str
    output_data: str
    confidence: float
    timestamp: datetime

class EnhancedMemorySystem:
    """Enhanced memory system with structured storage and retrieval"""

    def __init__(self):
        self.conversation_memory: List[ConversationRecord] = []
        self.knowledge_base = SimpleVectorStore()  # default embedding_dim=256
        self.agent_state_memory: List[AgentState] = []
        self.conversation_counter = 0

    def store_conversation(self, user_query: str, agent_responses: List[Dict[str, Any]],
                          metadata: Optional[Dict[str, Any]] = None):
        """Store a complete conversation"""
        session_id = f"conv_{self.conversation_counter}"
        self.conversation_counter += 1

        record = ConversationRecord(
            session_id=session_id,
            user_query=user_query,
            agent_responses=agent_responses,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )

        self.conversation_memory.append(record)

        # Extract and store key facts to knowledge base
        for response in agent_responses:
            if isinstance(response, dict) and 'findings' in response:
                self.store_knowledge(
                    content=response['findings'],
                    topic=(metadata.get('topic') if metadata else 'general') or 'general',
                    source=response.get('agent', 'unknown'),
                    confidence=response.get('confidence', 0.8)
                )

        return session_id

    def store_knowledge(self, content: str, topic: str, source: str, confidence: float = 0.8):
        """Store a fact or finding in the knowledge base"""
        metadata = {
            'topic': topic,
            'source': source,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat(),
            'provenance': f'agent:{source}'
        }
        return self.knowledge_base.add_memory(content, metadata)

    def store_agent_state(self, agent_name: str, task_description: str,
                         input_data: str, output_data: str, confidence: float):
        """Store agent state information"""
        state = AgentState(
            agent_name=agent_name,
            task_description=task_description,
            input_data=input_data,
            output_data=output_data,
            confidence=confidence,
            timestamp=datetime.now()
        )
        self.agent_state_memory.append(state)

    def search_knowledge(self, query: str, by_topic: Optional[str] = None,
                         top_k: int = 5) -> List[MemoryRecord]:
        """Search knowledge base by similarity or topic"""
        return self.knowledge_base.search(query, top_k, by_topic)

    def search_by_keyword(self, keyword: str) -> List[MemoryRecord]:
        """Search knowledge base by keyword"""
        return self.knowledge_base.search_by_keyword(keyword)

    def get_conversation_history(self, session_id: Optional[str] = None):
        """Get conversation history"""
        if session_id:
            return [conv for conv in self.conversation_memory if conv.session_id == session_id]
        return self.conversation_memory[-10:]  # Return last 10 conversations

    def get_agent_states(self, agent_name: Optional[str] = None):
        """Get agent state memory"""
        if agent_name:
            return [state for state in self.agent_state_memory if state.agent_name == agent_name]
        return self.agent_state_memory[-20:]  # Return last 20 states

    def find_similar_conversations(self, query: str, threshold: float = 0.0):
        """Find similar past conversations to avoid redundant work"""
        relevant_memories = self.knowledge_base.search(query, top_k=3)
        similar_conversations = []
        for memory in relevant_memories:
            for conv in self.conversation_memory:
                for response in conv.agent_responses:
                    if isinstance(response, dict) and memory.content in str(response.get('findings', '')):
                        similar_conversations.append({
                            'session_id': conv.session_id,
                            'user_query': conv.user_query,
                            'findings': memory.content,
                            'similarity': memory.metadata.get('similarity_score', 0.0)
                        })
        return similar_conversations
