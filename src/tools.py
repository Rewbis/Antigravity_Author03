import os
from langchain_community.tools.tavily_search import TavilySearchResults

def get_tavily_tool():
    """Returns the Tavily Search tool."""
    # Ensure API key is set in environment or loaded from .env
    # For now, we assume it's set or will be passed
    return TavilySearchResults()
