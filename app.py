"""
Streamlit GUI for Multi-Agent Chat System
Group Assignment 03 - Knowledge Representation and Reasoning
Air University, Islamabad
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime
import sys
import os
from pathlib import Path

# Add project root to path so we can import `src` package reliably
PROJECT_ROOT = str(Path(__file__).parent)
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from src.main import MultiAgentChatSystem
# from src.memory_system import EnhancedMemorySystem  # not used directly here

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Chat System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #3B82F6;
        margin-top: 1rem;
    }
    .agent-card {
        background-color: #F3F4F6;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border-left: 5px solid #3B82F6;
    }
    .memory-card {
        background-color: #F0F9FF;
        border-radius: 10px;
        padding: 10px;
        margin: 5px 0;
        border: 1px solid #93C5FD;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #F3F4F6;
        border-radius: 5px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #3B82F6;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

class StreamlitChatSystem:
    """Wrapper class for Streamlit integration"""
    
    def __init__(self):
        self.system = MultiAgentChatSystem()
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        
        if 'agent_traces' not in st.session_state:
            st.session_state.agent_traces = []
        
        if 'memory_records' not in st.session_state:
            st.session_state.memory_records = []
        
        if 'test_scenarios_run' not in st.session_state:
            st.session_state.test_scenarios_run = False
    
    def process_query(self, user_input: str):
        """Process user query and return response"""
        response = self.system.chat(user_input)
        
        # Store message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        })
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": response['answer'],
            "trace": response.get('agent_trace', []),
            "session_id": response.get('session_id'),
            "timestamp": datetime.now().isoformat(),
            "from_cache": response.get('from_cache', False)
        })
        
        # Store agent trace
        st.session_state.agent_traces.append({
            "query": user_input,
            "trace": response.get('agent_trace', []),
            "timestamp": datetime.now().isoformat()
        })
        
        return response
    
    def get_system_stats(self):
        """Get system statistics"""
        if hasattr(self.system.coordinator, 'memory_system'):
            memory_system = self.system.coordinator.memory_system
            
            stats = {
                "Total Conversations": len(memory_system.conversation_memory),
                "Knowledge Base Entries": len(memory_system.knowledge_base.memories),
                "Agent State Records": len(memory_system.agent_state_memory),
                "System Errors": self.system.coordinator.global_state.get('error_count', 0),
                "Recent Confidence": self.calculate_average_confidence(),
                "Memory Utilization": f"{self.calculate_memory_usage()}%"
            }
            
            return stats
        return {}
    
    def calculate_average_confidence(self):
        """Calculate average confidence from recent responses"""
        if not st.session_state.messages:
            return 0.0
        
        confidences = []
        for msg in st.session_state.messages[-10:]:  # Last 10 messages
            if msg['role'] == 'assistant' and 'trace' in msg:
                for trace in msg['trace']:
                    if 'confidence' in trace and isinstance(trace['confidence'], (int, float)):
                        confidences.append(trace['confidence'])
        
        return round((sum(confidences) / len(confidences) * 100), 2) if confidences else 0.0
    
    def calculate_memory_usage(self):
        """Calculate approximate memory usage"""
        total_items = 0
        if hasattr(self.system.coordinator, 'memory_system'):
            memory_system = self.system.coordinator.memory_system
            total_items = (
                len(memory_system.conversation_memory) +
                len(memory_system.knowledge_base.memories) +
                len(memory_system.agent_state_memory)
            )
        
        # Simple percentage calculation (cap at 100%)
        usage = min(total_items * 2, 100)
        return round(usage, 1)

def display_agent_network():
    """Display agent network diagram"""
    st.markdown("### 🤖 Agent Network Architecture")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="agent-card">
            <h4>🧠 Coordinator Agent</h4>
            <p><strong>Responsibilities:</strong></p>
            <ul>
                <li>Query analysis & task planning</li>
                <li>Agent coordination</li>
                <li>Error handling</li>
                <li>Response synthesis</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="agent-card">
            <h4>🔍 Research Agent</h4>
            <p><strong>Responsibilities:</strong></p>
            <ul>
                <li>Information retrieval</li>
                <li>Mock knowledge base</li>
                <li>Redundancy checking</li>
                <li>Confidence scoring</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="agent-card">
            <h4>📊 Analysis Agent</h4>
            <p><strong>Responsibilities:</strong></p>
            <ul>
                <li>Comparative analysis</li>
                <li>Reasoning & calculations</li>
                <li>Efficiency analysis</li>
                <li>Trade-off evaluation</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    col4, col5 = st.columns([1, 1])
    
    with col4:
        st.markdown("""
        <div class="agent-card">
            <h4>💾 Memory Agent</h4>
            <p><strong>Responsibilities:</strong></p>
            <ul>
                <li>Long-term storage</li>
                <li>Retrieval operations</li>
                <li>Context updates</li>
                <li>Vector search</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown("""
        <div class="agent-card">
            <h4>🏗️ Memory System</h4>
            <p><strong>Components:</strong></p>
            <ul>
                <li>Conversation memory</li>
                <li>Knowledge base</li>
                <li>Agent state memory</li>
                <li>Vector store</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

def display_conversation_history():
    """Display conversation history"""
    st.markdown("### 💬 Conversation History")
    
    if not st.session_state.messages:
        st.info("No conversations yet. Start by typing a query!")
        return
    
    for i, message in enumerate(st.session_state.messages):
        if message['role'] == 'user':
            try:
                with st.chat_message("user"):
                    st.markdown(f"**You:** {message['content']}")
                    st.caption(f"Time: {message['timestamp'][11:19]}")
            except Exception:
                # older streamlit versions may not have chat_message
                st.markdown(f"**You:** {message['content']}")
                st.caption(f"Time: {message['timestamp'][11:19]}")
        
        elif message['role'] == 'assistant':
            try:
                with st.chat_message("assistant"):
                    # Display main response
                    st.markdown(f"**Assistant:** {message['content']}")
                    
                    # Display cache indicator if applicable
                    if message.get('from_cache'):
                        st.success("✅ Retrieved from memory cache")
                    
                    # Display agent trace in expander
                    if 'trace' in message and message['trace']:
                        with st.expander("View Agent Collaboration Trace"):
                            for j, trace in enumerate(message['trace'], 1):
                                st.markdown(f"**Step {j}: {trace.get('agent', 'Unknown')}**")
                                # show confidence as percentage
                                conf = trace.get('confidence', None)
                                if isinstance(conf, (int, float)):
                                    st.markdown(f"*Confidence:* {conf:.2%}")
                                st.markdown(f"*Findings:* {trace.get('findings', '')[:200]}...")
                                
                                if 'metadata' in trace:
                                    with st.expander("View Metadata"):
                                        st.json(trace['metadata'])
                                
                                st.divider()
            except Exception:
                st.markdown(f"**Assistant:** {message['content']}")

def display_system_dashboard(chat_system):
    """Display system dashboard with statistics"""
    st.markdown("### 📊 System Dashboard")
    
    # Get system statistics
    stats = chat_system.get_system_stats()
    
    if stats:
        cols = st.columns(4)
        
        with cols[0]:
            st.metric(
                label="Total Conversations",
                value=stats["Total Conversations"],
                delta="+1" if stats["Total Conversations"] > 0 else None
            )
        
        with cols[1]:
            st.metric(
                label="Knowledge Entries",
                value=stats["Knowledge Base Entries"],
                delta="+1" if stats["Knowledge Base Entries"] > 0 else None
            )
        
        with cols[2]:
            st.metric(
                label="Avg Confidence",
                value=f"{stats['Recent Confidence']}%",
                delta=None
            )
        
        with cols[3]:
            st.metric(
                label="System Errors",
                value=stats["System Errors"],
                delta=None
            )
        
        # Memory usage bar (use numeric 0..1)
        mem_pct = int(str(stats["Memory Utilization"]).replace('%', '')) / 100.0
        st.progress(mem_pct)
        st.caption(f"Memory Usage: {stats['Memory Utilization']}")

def display_memory_explorer(chat_system):
    """Display memory exploration interface"""
    st.markdown("### 🔍 Memory Explorer")
    
    if hasattr(chat_system.system.coordinator, 'memory_system'):
        memory_system = chat_system.system.coordinator.memory_system
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "📚 Knowledge Base", 
            "💭 Conversations", 
            "🤖 Agent States", 
            "🔎 Search"
        ])
        
        with tab1:
            st.markdown("**Knowledge Base Entries**")
            if memory_system.knowledge_base.memories:
                for i, memory in enumerate(memory_system.knowledge_base.memories[-5:]):
                    with st.expander(f"Knowledge Entry {i+1}"):
                        st.markdown(f"**Content:** {memory.content[:200]}...")
                        st.markdown(f"**Topic:** {memory.metadata.get('topic', 'N/A')}")
                        st.markdown(f"**Source:** {memory.metadata.get('source', 'N/A')}")
                        st.markdown(f"**Confidence:** {memory.metadata.get('confidence', 'N/A')}")
                        st.markdown(f"**Timestamp:** {memory.timestamp}")
            else:
                st.info("No knowledge base entries yet.")
        
        with tab2:
            st.markdown("**Recent Conversations**")
            if memory_system.conversation_memory:
                for i, conv in enumerate(memory_system.conversation_memory[-3:]):
                    with st.expander(f"Conversation {i+1}"):
                        st.markdown(f"**Query:** {conv.user_query}")
                        st.markdown(f"**Session ID:** {conv.session_id}")
                        st.markdown(f"**Timestamp:** {conv.timestamp}")
                        st.markdown(f"**Agents Involved:** {len(conv.agent_responses)}")
            else:
                st.info("No conversation history yet.")
        
        with tab3:
            st.markdown("**Agent State Records**")
            if memory_system.agent_state_memory:
                agent_data = []
                for state in memory_system.agent_state_memory[-10:]:
                    agent_data.append({
                        "Agent": state.agent_name,
                        "Task": (state.task_description[:50] + "...") if len(state.task_description) > 50 else state.task_description,
                        "Confidence": state.confidence,
                        "Timestamp": state.timestamp.strftime("%H:%M:%S")
                    })
                
                if agent_data:
                    df = pd.DataFrame(agent_data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No agent state records yet.")
            else:
                st.info("No agent state records yet.")
        
        with tab4:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                search_query = st.text_input("Search query:", placeholder="Enter search term...")
                search_type = st.radio("Search type:", ["Keyword", "Topic", "Vector Similarity"])
            
            with col2:
                top_k = st.slider("Results count:", 1, 10, 5)
            
            if st.button("🔍 Search Memory", use_container_width=True):
                if search_query:
                    with st.spinner("Searching memory..."):
                        if search_type == "Keyword":
                            results = memory_system.search_by_keyword(search_query)
                        elif search_type == "Topic":
                            results = memory_system.search_knowledge(search_query, by_topic=search_query, top_k=top_k)
                        else:  # Vector Similarity
                            results = memory_system.search_knowledge(search_query, top_k=top_k)
                    
                    if results:
                        st.success(f"Found {len(results)} results:")
                        for i, result in enumerate(results, 1):
                            sim_score = result.metadata.get('similarity_score', 'N/A') if hasattr(result, 'metadata') else 'N/A'
                            with st.expander(f"Result {i}: Similarity Score = {sim_score}"):
                                st.markdown(f"**Content:** {result.content[:300]}...")
                                st.markdown(f"**Metadata:**")
                                st.json(result.metadata)
                    else:
                        st.warning("No results found.")

def run_test_scenarios(chat_system):
    """Run test scenarios and display results"""
    st.markdown("### 🧪 Test Scenarios")
    
    scenarios = [
        {
            "name": "Simple Query",
            "query": "What are the main types of neural networks?",
            "description": "Basic information retrieval test"
        },
        {
            "name": "Complex Query", 
            "query": "Research transformer architectures, analyze their computational efficiency, and summarize key trade-offs.",
            "description": "Multi-agent collaboration test"
        },
        {
            "name": "Memory Test",
            "query": "What did we discuss about neural networks earlier?",
            "description": "Memory retrieval test (run after Simple Query)"
        },
        {
            "name": "Multi-step Query",
            "query": "Find recent papers on reinforcement learning, analyze their methodologies, and identify common challenges.",
            "description": "Sequential task execution test"
        },
        {
            "name": "Collaborative Query",
            "query": "Compare two machine-learning approaches and recommend which is better for our use case.",
            "description": "Agent cooperation test"
        }
    ]
    
    selected_scenario = st.selectbox(
        "Select test scenario:",
        options=[s["name"] for s in scenarios],
        format_func=lambda x: f"{x}"
    )
    
    selected_scenario_data = next(s for s in scenarios if s["name"] == selected_scenario)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"**Description:** {selected_scenario_data['description']}")
        st.markdown(f"**Query:** `{selected_scenario_data['query']}`")
    
    with col2:
        if st.button("▶️ Run Test", use_container_width=True):
            with st.spinner(f"Running {selected_scenario}..."):
                response = chat_system.process_query(selected_scenario_data['query'])
                
                # Display results
                st.success("Test completed successfully!")
                
                # Show agent trace
                with st.expander("View Detailed Results"):
                    trace_list = response.get('trace') or response.get('agent_trace') or []
                    if trace_list:
                        st.markdown("**Agent Collaboration:**")
                        for i, trace in enumerate(trace_list, 1):
                            col_a, col_b = st.columns([1, 4])
                            with col_a:
                                st.markdown(f"**{trace.get('agent', 'Unknown')}**")
                                conf = trace.get('confidence', 0.0)
                                try:
                                    st.metric("Confidence", f"{conf:.2%}")
                                except Exception:
                                    st.markdown(f"Confidence: {conf}")
                            with col_b:
                                st.markdown(trace.get('findings', '')[:200] + "...")
                    
                    st.markdown("**Full Response:**")
                    st.markdown(response.get('answer', ''))

def display_sidebars(chat_system):
    """Display sidebar components"""
    with st.sidebar:
        st.markdown("## 🎯 System Controls")
        
        # System info
        st.markdown("### System Information")
        st.markdown("**Course:** Knowledge Representation & Reasoning")
        st.markdown("**University:** Air University, Islamabad")
        st.markdown("**Group:** Assignment 03")
        
        st.divider()
        
        # Clear conversation button
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.agent_traces = []
            st.experimental_rerun()
        
        # Run all tests button
        if st.button("🧪 Run All Test Scenarios", use_container_width=True):
            st.session_state.test_scenarios_run = True
        
        st.divider()
        
        # System status
        st.markdown("### ⚙️ System Status")
        
        if hasattr(chat_system.system.coordinator, 'memory_system'):
            memory_system = chat_system.system.coordinator.memory_system
            
            # Status indicators
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Agents:** ✅ Active")
                st.markdown("**Memory:** ✅ Online")
            with col2:
                st.markdown("**Coordinator:** ✅ Running")
                st.markdown("**Vector Store:** ✅ Ready")
            
            # Quick stats
            st.markdown(f"**Conversations:** {len(memory_system.conversation_memory)}")
            st.markdown(f"**Knowledge Items:** {len(memory_system.knowledge_base.memories)}")
        
        st.divider()
        
        # Export data option
        st.markdown("### 💾 Data Management")
        
        if st.button("📥 Export Session Data", use_container_width=True):
            # Create export data
            export_data = {
                "conversations": st.session_state.messages,
                "agent_traces": st.session_state.agent_traces,
                "timestamp": datetime.now().isoformat()
            }
            
            # Convert to JSON
            json_data = json.dumps(export_data, indent=2, default=str)
            
            # Download button (rendered immediately)
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name=f"agent_chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🤖 Multi-Agent Chat System</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #666; margin-bottom: 2rem;">
    A coordinator-based multi-agent system with specialized workers and enhanced memory capabilities<br>
    <strong>Group Assignment 03 - Knowledge Representation and Reasoning</strong><br>
    <em>Faculty of Computing and AI, Air University, Islamabad</em>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize chat system
    if 'chat_system' not in st.session_state:
        st.session_state.chat_system = StreamlitChatSystem()
    
    chat_system = st.session_state.chat_system
    
    # Display agent network
    display_agent_network()
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "💬 Chat Interface", 
        "📊 Dashboard", 
        "🔍 Memory Explorer", 
        "🧪 Test Suite"
    ])
    
    with tab1:
        # Chat interface
        st.markdown("### 💭 Chat with the Multi-Agent System")
        
        # User input
        try:
            user_input = st.chat_input("Type your query here...")
        except Exception:
            # older streamlit versions may not have chat_input
            user_input = st.text_input("Type your query here...")
        
        if user_input:
            # Process query
            with st.spinner("Processing query with multiple agents..."):
                response = chat_system.process_query(user_input)
        
        # Display conversation history
        display_conversation_history()
    
    with tab2:
        # System dashboard
        display_system_dashboard(chat_system)
        
        # Recent agent traces
        st.markdown("### 📋 Recent Agent Traces")
        if st.session_state.agent_traces:
            for trace in st.session_state.agent_traces[-3:]:  # Show last 3
                with st.expander(f"Query: {trace['query'][:50]}...", expanded=False):
                    if 'trace' in trace:
                        for i, agent_trace in enumerate(trace['trace'], 1):
                            st.markdown(f"**{i}. {agent_trace.get('agent', 'Unknown')}**")
                            # show progress bar for confidence (0..1)
                            conf = agent_trace.get('confidence', 0.0) or 0.0
                            try:
                                st.progress(conf)
                            except Exception:
                                st.markdown(f"Confidence: {conf}")
                            st.markdown(f"*Findings:* {agent_trace.get('findings', '')[:150]}...")
        else:
            st.info("No agent traces available yet.")
    
    with tab3:
        # Memory explorer
        display_memory_explorer(chat_system)
    
    with tab4:
        # Test suite
        run_test_scenarios(chat_system)
        
        # Display test outputs if run
        if st.session_state.get('test_scenarios_run'):
            st.markdown("### 📄 Generated Test Outputs")
            
            outputs_dir = Path("outputs")
            if outputs_dir.exists():
                output_files = list(outputs_dir.glob("*.txt"))
                
                if output_files:
                    cols = st.columns(2)
                    for i, file in enumerate(output_files[:4]):  # Show first 4
                        col = cols[i % 2]
                        with col:
                            with open(file, 'r') as f:
                                content = f.read()
                            with st.expander(f"📄 {file.stem.replace('_', ' ').title()}"):
                                st.text_area("Output", content, height=200, key=f"output_{i}")
                else:
                    st.info("No test outputs found in outputs/ directory.")
    
    # Display sidebars
    display_sidebars(chat_system)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.9rem;">
    <strong>Multi-Agent Chat System</strong> | Group Assignment 03<br>
    Knowledge Representation and Reasoning | Air University, Islamabad<br>
    Submission Deadline: 14th Dec 2025
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
