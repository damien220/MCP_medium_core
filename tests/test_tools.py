"""
Test script for the tools package

This script demonstrates and tests the basic functionality of the tools system.
"""

import asyncio
from tools.loader import ToolLoader


async def main():
    """Main test function."""
    print("=" * 60)
    print("Testing Tools Package")
    print("=" * 60)
    
    # Initialize the tool loader
    print("\n1. Initializing ToolLoader...")
    loader = ToolLoader()
    print(f"   ✓ ToolLoader created: {loader}")
    
    # Load tools
    print("\n2. Loading tools from directories...")
    count = loader.load_tools()
    print(f"   ✓ Loaded {count} tool(s)")
    
    # List available tools
    print("\n3. Available tools:")
    tools = loader.list_tools()
    for tool_name in tools:
        print(f"   - {tool_name}")
    
    # Get tool definitions
    print("\n4. Tool definitions:")
    definitions = loader.get_tool_definitions()
    for definition in definitions:
        print(f"\n   Tool: {definition.name}")
        print(f"   Description: {definition.description}")
        print(f"   Parameters: {definition.parameters.properties.keys()}")
        print(f"   Required: {definition.parameters.required}")
    
    # Test web search tool
    print("\n5. Testing web_search tool:")
    success, result = await loader.execute_tool(
        "web_search",
        {"query": "Python MCP server", "max_results": 3}
    )
    if success:
        print(f"   ✓ Search successful!")
        print(f"   Query: {result['query']}")
        print(f"   Result count: {result['result_count']}")
        print(f"   First result: {result['results'][0]['title']}")
    else:
        print(f"   ✗ Search failed: {result}")
    
    # Test weather tool
    print("\n6. Testing get_weather tool:")
    success, result = await loader.execute_tool(
        "get_weather",
        {"location": "New York", "units": "celsius"}
    )
    if success:
        print(f"   ✓ Weather query successful!")
        print(f"   Location: {result['location']}")
        print(f"   Temperature: {result['temperature']}°{result['units']}")
        print(f"   Conditions: {result['conditions']}")
        print(f"   Humidity: {result['humidity']}%")
    else:
        print(f"   ✗ Weather query failed: {result}")
    
    # Test validation (missing required parameter)
    print("\n7. Testing validation (missing required parameter):")
    success, result = await loader.execute_tool(
        "web_search",
        {"max_results": 5}  # Missing 'query'
    )
    if not success:
        print(f"   ✓ Validation correctly failed: {result}")
    else:
        print(f"   ✗ Validation should have failed")
    
    # Test validation (unknown tool)
    print("\n8. Testing unknown tool:")
    success, result = await loader.execute_tool(
        "unknown_tool",
        {"param": "value"}
    )
    if not success:
        print(f"   ✓ Correctly rejected unknown tool: {result}")
    else:
        print(f"   ✗ Should have rejected unknown tool")
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
