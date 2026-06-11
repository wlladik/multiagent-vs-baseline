# Personal Finance Coach AI

A multi-agent system designed for intelligent personal finance analysis.

## Project Description
The system is built on LangGraph and features a crew of specialized agents that process user queries against a transaction database.
- **Supervisor:** Handles routing and security filtering.
- **Data Analyst:** Executes SQL queries and pattern analysis.
- **Financial Coach:** Generates empathetic, actionable financial advice.

## Technical Stack
- **Framework:** LangGraph, LangChain
- **LLM:** OpenAI (via OpenRouter)
- **Database:** SQLite
- **Observability:** LangSmith (tracing & evaluation)
- **UI:** Streamlit