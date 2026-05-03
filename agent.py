import os
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
from rag import retrieve_context
from tools import search_web

load_dotenv()

# LLM setup
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1
)

# ─── State Definition ───────────────────────────────────────────────────────
class AgentState(TypedDict):
    query: str           # User ka question
    route: str           # Router ka decision: debales / general / both
    rag_context: str     # RAG se retrieved context
    serp_results: str    # Web search results
    final_answer: str    # Final response


# ─── Node 1: Router ─────────────────────────────────────────────────────────
def router_node(state: AgentState) -> AgentState:
    query = state["query"]

    prompt = f"""You are a query classifier for Debales AI assistant.

Classify the following query into exactly one of these categories:
- "debales" → Query is about Debales AI (company, product, features, pricing, integrations, chatbot, sales AI, blog posts)
- "general" → Query has nothing to do with Debales AI (general knowledge, news, other companies, coding help, etc.)
- "both" → Query involves both Debales AI AND general information

Query: "{query}"

Respond with ONLY one word — either: debales, general, or both
Do not add any explanation."""

    response = llm.invoke([HumanMessage(content=prompt)])
    route = response.content.strip().lower()

    # Safety check
    if route not in ["debales", "general", "both"]:
        route = "general"

    print(f"\n[Router] Query: '{query}' → Route: {route}")
    return {**state, "route": route}


# ─── Node 2: RAG Retriever ───────────────────────────────────────────────────
def rag_node(state: AgentState) -> AgentState:
    query = state["query"]
    print("[RAG] Retrieving from knowledge base...")
    context = retrieve_context(query)
    print(f"[RAG] Retrieved {len(context)} characters")
    return {**state, "rag_context": context}


# ─── Node 3: SERP Searcher ───────────────────────────────────────────────────
def serp_node(state: AgentState) -> AgentState:
    query = state["query"]
    print("[SERP] Searching the web...")
    results = search_web(query)
    print(f"[SERP] Got {len(results)} characters")
    return {**state, "serp_results": results}


# ─── Node 4: Answer Generator ────────────────────────────────────────────────
def answer_node(state: AgentState) -> AgentState:
    query = state["query"]
    rag_context = state.get("rag_context", "")
    serp_results = state.get("serp_results", "")

    # Build context block
    context_parts = []
    if rag_context:
        context_parts.append(f"=== Debales AI Knowledge Base ===\n{rag_context}")
    if serp_results:
        context_parts.append(f"=== Web Search Results ===\n{serp_results}")

    full_context = "\n\n".join(context_parts) if context_parts else "No context available."

    prompt = f"""You are a helpful assistant for Debales AI.

Use the context below to answer the user's question accurately.

{full_context}

User Question: {query}

Important rules:
1. Answer ONLY based on the provided context
2. If the context does not have enough information, clearly say: "I don't have enough information to answer this accurately."
3. Never make up facts or hallucinate
4. Be clear, concise and helpful
5. If answering about Debales AI, be specific about their features/offerings"""

    print("[Answer] Generating final response...")
    response = llm.invoke([HumanMessage(content=prompt)])
    return {**state, "final_answer": response.content}


# ─── Conditional Edge Functions ──────────────────────────────────────────────
def route_after_router(state: AgentState) -> str:
    """Router ke baad kahan jaaye"""
    route = state["route"]
    if route == "debales":
        return "rag"
    elif route == "general":
        return "serp"
    else:  # both
        return "rag"  # both case mein pehle RAG, phir SERP

def route_after_rag(state: AgentState) -> str:
    """RAG ke baad: agar 'both' hai to SERP bhi chalao, warna answer pe jao"""
    if state["route"] == "both":
        return "serp"
    return "answer"


# ─── Build LangGraph ─────────────────────────────────────────────────────────
def build_agent():
    graph = StateGraph(AgentState)

    # Nodes add karo
    graph.add_node("router", router_node)
    graph.add_node("rag", rag_node)
    graph.add_node("serp", serp_node)
    graph.add_node("answer", answer_node)

    # Entry point
    graph.set_entry_point("router")

    # Router ke baad conditional routing
    graph.add_conditional_edges(
        "router",
        route_after_router,
        {
            "rag": "rag",
            "serp": "serp"
        }
    )

    # RAG ke baad: debales → answer, both → serp
    graph.add_conditional_edges(
        "rag",
        route_after_rag,
        {
            "serp": "serp",
            "answer": "answer"
        }
    )

    # SERP ke baad always answer
    graph.add_edge("serp", "answer")

    # Answer ke baad END
    graph.add_edge("answer", END)

    return graph.compile()