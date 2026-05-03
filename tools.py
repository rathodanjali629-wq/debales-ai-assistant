import os
import requests

def search_web(query: str) -> str:
    """Tavily API se web search karo"""
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return "TAVILY_API_KEY not set in .env file."

    try:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": api_key,
            "query": query,
            "max_results": 4,
            "search_depth": "basic",
            "include_answer": True  # Tavily gives direct answer too
        }

        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()

        output_parts = []

        # Direct answer agar available ho
        if data.get("answer"):
            output_parts.append(f"Direct Answer: {data['answer']}")

        # Individual results
        for r in data.get("results", []):
            title = r.get("title", "")
            content = r.get("content", "")[:500]
            source_url = r.get("url", "")
            output_parts.append(f"Title: {title}\nURL: {source_url}\nContent: {content}")

        if not output_parts:
            return "No results found for this query."

        return "\n\n".join(output_parts)

    except requests.exceptions.Timeout:
        return "Search timed out. Please try again."
    except Exception as e:
        return f"Search error: {str(e)}"