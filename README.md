# Debales AI Assistant

A LangGraph-based AI agent that answers questions about Debales AI using RAG,
and handles general queries using Tavily web search.

## Architecture
## Setup

### 1. Clone and create virtual environment
```bash
git clone <your-repo-url>
cd debales-agent
python -m venv venv
source venv/bin/activate       # Mac/Linux
venv\Scripts\activate          # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set API keys
```bash
cp .env.example .env
# Open .env and add your keys
```

Get keys from:
- Groq: https://console.groq.com (free)
- Tavily: https://tavily.com (free — 1000 searches/month)

### 4. Build knowledge base (run once)
```bash
python main.py setup
```

### 5. Start chatbot
```bash
python main.py
```

## Example Queries

| Query | Route Used |
|-------|-----------|
| "What is Debales AI?" | RAG |
| "What are Debales AI pricing plans?" | RAG |
| "What is the capital of France?" | SERP |
| "How does Debales AI compare to other chatbot tools?" | Both |

## Tech Stack
- **LangGraph** — Agent workflow orchestration
- **LangChain + Groq (LLaMA 3.3 70B)** — LLM
- **ChromaDB + SentenceTransformers** — Vector store + embeddings
- **BeautifulSoup** — Web scraping
- **Tavily** — Web search API