"""
Web Search Tool

Example tool implementation for performing web searches.
This is a minimal implementation for testing purposes.
"""

from typing import Dict, Any
from tools.base import BaseTool


class WebSearchTool(BaseTool):
    """
    A tool for performing web searches.
    
    This is a minimal example implementation that simulates web search functionality.
    In a real application, this would integrate with actual search APIs.
    """
    
    def __init__(self):
        """Initialize the web search tool."""
        super().__init__()
    
    def get_name(self) -> str:
        """Get the tool name."""
        return "web_search"
    
    def get_description(self) -> str:
        """Get the tool description."""
        return "Search the web for information based on a query string"
    
    def get_parameters_schema(self) -> Dict[str, Any]:
        """
        Get the parameter schema for web search.
        
        Returns:
            Dict[str, Any]: Schema defining query and optional max_results parameters
        """
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query string"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of search results to return (default: 5)"
                }
            },
            "required": ["query"]
        }
    
    async def execute(self, query: str, max_results: int = 5, **kwargs) -> Dict[str, Any]:
        """
        Execute a web search.
        
        This is a minimal implementation that returns mock data for testing.
        In a production environment, this would call actual search APIs.
        
        Args:
            query: The search query string
            max_results: Maximum number of results to return
            **kwargs: Additional arguments (ignored)
            
        Returns:
            Dict[str, Any]: Search results containing query and results list
        """
        # Mock implementation for testing
        results = []
        for i in range(min(max_results, 5)):
            results.append({
                "title": f"Search Result {i+1} for '{query}'",
                "url": f"https://example.com/result{i+1}",
                "snippet": f"This is a mock search result snippet {i+1} for the query: {query}"
            })
        
        return {
            "query": query,
            "result_count": len(results),
            "results": results
        }
