import os
import sys
from dotenv import load_dotenv
from rag import build_knowledge_base, get_collection
from agent import build_agent

load_dotenv()

def check_env():
    """Check karo ki API keys set hain"""
    missing = []
    if not os.getenv("GROQ_API_KEY"):
        missing.append("GROQ_API_KEY")
    if not os.getenv("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")
    if missing:
        print(f"[ERROR] Missing API keys in .env: {', '.join(missing)}")
        sys.exit(1)

def setup_mode():
    """Knowledge base build karo"""
    print("=" * 50)
    print("  SETUP MODE — Building Knowledge Base")
    print("=" * 50)
    build_knowledge_base()
    print("Setup done! Run 'python main.py' to start chatting.")

def chat_mode():
    """Chatbot run karo"""
    # Knowledge base check
    if not get_collection():
        print("Knowledge base not found. Building it now...")
        build_knowledge_base()

    agent = build_agent()

    print("\n" + "=" * 50)
    print("  Debales AI Assistant")
    print("  Type 'quit' to exit")
    print("=" * 50 + "\n")

    while True:
        try:
            query = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not query:
            continue

        if query.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
            break

        # Initial state
        initial_state = {
            "query": query,
            "route": "",
            "rag_context": "",
            "serp_results": "",
            "final_answer": ""
        }

        try:
            result = agent.invoke(initial_state)
            print(f"\nAssistant: {result['final_answer']}\n")
            print("-" * 50)
        except Exception as e:
            print(f"\n[Error] {str(e)}\n")

if __name__ == "__main__":
    check_env()

    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup_mode()
    else:
        chat_mode()