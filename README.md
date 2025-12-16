# Multi-Agent Chat System

A Python-based multi-agent system with coordinator orchestration, specialized worker agents, and enhanced memory capabilities.

## Architecture Overview
┌─────────────────────────────────────────────────────────────┐
│ User Interface │
└───────────────────────────┬─────────────────────────────────┘
│
┌───────────────────────────▼─────────────────────────────────┐
│ Coordinator Agent │
│ ┌──────────────────────────────────────────────────┐ │
│ │ • Query Analysis & Task Planning │ │
│ │ • Agent Coordination & Sequencing │ │
│ │ • Error Handling & Fallback Strategies │ │
│ │ • Response Synthesis │ │
│ └──────────────────────────────────────────────────┘ │
└─────────────┬──────────────────────────────┬───────────────┘
│ │
┌─────────▼────────────┐ ┌────────────▼────────────┐
│ Research Agent │ │ Analysis Agent │
│ ────────────── │ │ ────────────── │
│ • Information │ │ • Comparisons │
│ Retrieval │ │ • Reasoning │
│ • Mock Knowledge │ │ • Calculations │
│ Base │ │ • Trade-off Analysis │
└─────────────────────┘ └─────────────────────────┘
│ │
└──────────────┬───────────────┘
│
┌─────────▼────────────┐
│ Memory Agent │
│ ────────────── │
│ • Long-term │
│ Storage │
│ • Retrieval │
│ • Context Updates │
└─────────────────────┘
│
┌─────────▼────────────┐
│ Enhanced Memory │
│ System │
│ ─────────────────── │
│ • Conversation │
│ Memory │
│ • Knowledge Base │
│ • Agent State │
│ • Vector Search │
└─────────────────────┘

text

## Sequence Flow

1. **User Query Reception**: Coordinator receives natural language query
2. **Complexity Analysis**: Coordinator analyzes query and determines agent sequence
3. **Memory Check**: System checks for similar past queries
4. **Task Execution**: Coordinator orchestrates worker agents based on dependencies
5. **Memory Storage**: Results are stored in structured memory
6. **Response Synthesis**: Coordinator combines agent outputs into final answer
7. **User Response**: Final answer returned with agent collaboration trace

## Features

- **Multi-Agent Coordination**: Manager agent orchestrates three specialized workers
- **Structured Memory**: Vector-based memory with keyword and similarity search
- **Context Awareness**: Maintains conversation history and agent states
- **Adaptive Decision-Making**: Learns from past interactions
- **Error Handling**: Graceful degradation and fallback strategies
- **Traceable Outputs**: Detailed logs of agent collaboration

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd multi-agent-system

# To run tests
docker-compose run multi-agent-system python run.py --test