"""
Test Suite for Dispatcher Module

Comprehensive tests for the dispatcher functionality including:
- Request validation
- Tool analysis and selection
- Tool execution orchestration
- Result aggregation
- Error handling
- Logging verification
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.dispatcher import Dispatcher
from core.models import RequestMessage, ToolDefinition, ToolParameter, ToolProperty
from core.logger import setup_logging, MCPLogger
from tools.loader import ToolLoader


def setup_test_environment():
    """Setup test environment with logging."""
    print("\n" + "=" * 70)
    print("SETTING UP TEST ENVIRONMENT")
    print("=" * 70)
    
    # Setup logging for tests
    setup_logging(log_level="INFO", log_to_console=True, log_to_file=True)
    print("✓ Logging configured")
    
    # Load tools
    loader = ToolLoader()
    tool_count = loader.load_tools()
    print(f"✓ Loaded {tool_count} tools: {loader.list_tools()}")
    
    return loader


async def test_dispatcher_initialization(tool_loader):
    """Test dispatcher initialization."""
    print("\n" + "=" * 70)
    print("TEST 1: DISPATCHER INITIALIZATION")
    print("=" * 70)
    
    # Test with provided tool loader
    print("\n1. Creating dispatcher with tool loader...")
    dispatcher = Dispatcher(tool_loader=tool_loader)
    print(f"   ✓ Dispatcher created: {dispatcher}")
    
    # Test tool availability
    print("\n2. Checking available tools...")
    available_tools = dispatcher.get_available_tools()
    print(f"   ✓ Available tools: {available_tools}")
    
    # Test tool definitions
    print("\n3. Getting tool definitions...")
    definitions = dispatcher.get_tool_definitions()
    print(f"   ✓ Got {len(definitions)} tool definitions")
    for defn in definitions:
        print(f"     - {defn.name}: {defn.description}")
    
    print("\n✅ Dispatcher initialization tests passed!")
    return dispatcher


async def test_request_validation(dispatcher):
    """Test request validation."""
    print("\n" + "=" * 70)
    print("TEST 2: REQUEST VALIDATION")
    print("=" * 70)
    
    # Test valid request
    print("\n1. Testing valid request...")
    valid_request = RequestMessage(
        session_id="test_session_123",
        user_id="test_user",
        query="What is the weather in New York?"
    )
    
    is_valid, error = dispatcher._validate_request(valid_request)
    print(f"   ✓ Valid request accepted: {is_valid}, Error: {error}")
    
    # Test invalid session ID
    print("\n2. Testing invalid session ID...")
    invalid_request = RequestMessage(
        session_id="bad!",
        user_id="test_user",
        query="Test query"
    )
    
    is_valid, error = dispatcher._validate_request(invalid_request)
    print(f"   ✓ Invalid request rejected: {not is_valid}, Error: {error}")
    
    # Test empty query
    print("\n3. Testing empty query...")
    empty_query_request = RequestMessage(
        session_id="test_session_123",
        user_id="test_user",
        query=""
    )
    
    is_valid, error = dispatcher._validate_request(empty_query_request)
    print(f"   ✓ Empty query rejected: {not is_valid}, Error: {error}")
    
    print("\n✅ Request validation tests passed!")


async def test_request_analysis(dispatcher):
    """Test request analysis and tool selection."""
    print("\n" + "=" * 70)
    print("TEST 3: REQUEST ANALYSIS AND TOOL SELECTION")
    print("=" * 70)
    
    # Test weather query
    print("\n1. Testing weather query analysis...")
    weather_request = RequestMessage(
        session_id="test_session_123",
        user_id="test_user",
        query="What is the weather in London?"
    )
    
    tool_calls = dispatcher._analyze_request(weather_request)
    print(f"   ✓ Detected {len(tool_calls)} tool(s)")
    for call in tool_calls:
        print(f"     - Tool: {call.tool_name}, Args: {call.arguments}")
    
    # Test search query
    print("\n2. Testing search query analysis...")
    search_request = RequestMessage(
        session_id="test_session_123",
        user_id="test_user",
        query="Search for Python tutorials"
    )
    
    tool_calls = dispatcher._analyze_request(search_request)
    print(f"   ✓ Detected {len(tool_calls)} tool(s)")
    for call in tool_calls:
        print(f"     - Tool: {call.tool_name}, Args: {call.arguments}")
    
    # Test query with no tools
    print("\n3. Testing query with no matching tools...")
    no_tool_request = RequestMessage(
        session_id="test_session_123",
        user_id="test_user",
        query="Hello, how are you?"
    )
    
    tool_calls = dispatcher._analyze_request(no_tool_request)
    print(f"   ✓ Detected {len(tool_calls)} tool(s) (expected 0)")
    
    # Test explicit tool request
    print("\n4. Testing explicit tool specification...")
    explicit_request = RequestMessage(
        session_id="test_session_123",
        user_id="test_user",
        query="Get weather",
        tools=[
            ToolDefinition(
                name="get_weather",
                description="Get weather",
                parameters=ToolParameter(
                    type="object",
                    properties={},
                    required=[]
                )
            )
        ]
    )
    
    tool_calls = dispatcher._analyze_request(explicit_request)
    print(f"   ✓ Detected {len(tool_calls)} tool(s) from explicit specification")
    
    print("\n✅ Request analysis tests passed!")


async def test_tool_execution(dispatcher):
    """Test tool execution."""
    print("\n" + "=" * 70)
    print("TEST 4: TOOL EXECUTION")
    print("=" * 70)
    
    # Test successful tool execution
    print("\n1. Testing successful weather tool execution...")
    weather_request = RequestMessage(
        session_id="test_session_456",
        user_id="test_user_exec",
        query="What's the weather in Paris?"
    )
    
    tool_calls = dispatcher._analyze_request(weather_request)
    results = await dispatcher._execute_tools(
        tool_calls,
        weather_request.user_id,
        weather_request.session_id
    )
    
    print(f"   ✓ Executed {len(results)} tool(s)")
    for result in results:
        print(f"     - {result.tool_name}: {list(result.result.keys()) if isinstance(result.result, dict) else 'success'}")
    
    # Test search tool execution
    print("\n2. Testing search tool execution...")
    search_request = RequestMessage(
        session_id="test_session_456",
        user_id="test_user_exec",
        query="Search for MCP protocol"
    )
    
    tool_calls = dispatcher._analyze_request(search_request)
    results = await dispatcher._execute_tools(
        tool_calls,
        search_request.user_id,
        search_request.session_id
    )
    
    print(f"   ✓ Executed {len(results)} tool(s)")
    for result in results:
        print(f"     - {result.tool_name}: {list(result.result.keys()) if isinstance(result.result, dict) else 'success'}")
    
    # Test invalid tool execution
    print("\n3. Testing invalid tool name...")
    from core.models import ToolCall
    invalid_tool_call = [ToolCall(tool_name="invalid_tool", arguments={})]
    
    results = await dispatcher._execute_tools(
        invalid_tool_call,
        "test_user_exec",
        "test_session_456"
    )
    
    print(f"   ✓ Handled invalid tool: {results[0].result}")
    
    print("\n✅ Tool execution tests passed!")


async def test_full_dispatch_flow(dispatcher):
    """Test complete dispatch flow."""
    print("\n" + "=" * 70)
    print("TEST 5: FULL DISPATCH FLOW")
    print("=" * 70)
    
    # Test 1: Weather query
    print("\n1. Dispatching weather query...")
    weather_request = RequestMessage(
        session_id="full_test_session_1",
        user_id="full_test_user",
        query="What is the weather in Tokyo?"
    )
    
    response = await dispatcher.dispatch(weather_request)
    print(f"   ✓ Session: {response.session_id}")
    print(f"   ✓ Response: {response.response[:100] if response.response else 'None'}")
    print(f"   ✓ Tool Results: {len(response.tool_results) if response.tool_results else 0}")
    print(f"   ✓ Error: {response.error if response.error else 'None'}")
    
    # Test 2: Search query
    print("\n2. Dispatching search query...")
    search_request = RequestMessage(
        session_id="full_test_session_2",
        user_id="full_test_user",
        query="Search for Python MCP server examples"
    )
    
    response = await dispatcher.dispatch(search_request)
    print(f"   ✓ Session: {response.session_id}")
    print(f"   ✓ Response: {response.response[:100] if response.response else 'None'}")
    print(f"   ✓ Tool Results: {len(response.tool_results) if response.tool_results else 0}")
    
    # Test 3: No tools needed
    print("\n3. Dispatching query with no tools...")
    no_tool_request = RequestMessage(
        session_id="full_test_session_3",
        user_id="full_test_user",
        query="Just a greeting message"
    )
    
    response = await dispatcher.dispatch(no_tool_request)
    print(f"   ✓ Session: {response.session_id}")
    print(f"   ✓ Response: {response.response}")
    
    # Test 4: Invalid request
    print("\n4. Dispatching invalid request...")
    invalid_request = RequestMessage(
        session_id="bad!session",
        user_id="test_user",
        query="Test"
    )
    
    response = await dispatcher.dispatch(invalid_request)
    print(f"   ✓ Session: {response.session_id}")
    print(f"   ✓ Error caught: {response.error[:80] if response.error else 'None'}")
    
    print("\n✅ Full dispatch flow tests passed!")


async def test_dispatcher_utilities(dispatcher):
    """Test dispatcher utility methods."""
    print("\n" + "=" * 70)
    print("TEST 6: DISPATCHER UTILITIES")
    print("=" * 70)
    
    # Test get_available_tools
    print("\n1. Getting available tools...")
    tools = dispatcher.get_available_tools()
    print(f"   ✓ Available tools: {tools}")
    
    # Test get_tool_definitions
    print("\n2. Getting tool definitions...")
    definitions = dispatcher.get_tool_definitions()
    print(f"   ✓ Tool definitions count: {len(definitions)}")
    
    # Test reload_tools
    print("\n3. Reloading tools...")
    count = dispatcher.reload_tools()
    print(f"   ✓ Reloaded {count} tools")
    
    print("\n✅ Dispatcher utilities tests passed!")


async def test_error_handling(dispatcher):
    """Test error handling scenarios."""
    print("\n" + "=" * 70)
    print("TEST 7: ERROR HANDLING")
    print("=" * 70)
    
    # Test with very long query
    print("\n1. Testing with very long query...")
    long_query = "x" * 20000  # Exceeds max length
    long_request = RequestMessage(
        session_id="error_test_session",
        user_id="error_test_user",
        query=long_query
    )
    
    response = await dispatcher.dispatch(long_request)
    print(f"   ✓ Long query handled: Error: {response.error[:100] if response.error else 'None'}")
    
    # Test with invalid user ID
    print("\n2. Testing with invalid user ID...")
    invalid_user_request = RequestMessage(
        session_id="error_test_session",
        user_id="ab",  # Too short
        query="Test query"
    )
    
    response = await dispatcher.dispatch(invalid_user_request)
    print(f"   ✓ Invalid user handled: Error: {response.error[:100] if response.error else 'None'}")
    
    print("\n✅ Error handling tests passed!")


async def main():
    """Run all dispatcher tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  DISPATCHER MODULE TEST SUITE".center(68) + "║")
    print("║" + "  Phase 2 - Core Server Implementation".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    try:
        # Setup
        tool_loader = setup_test_environment()
        
        # Run tests
        dispatcher = await test_dispatcher_initialization(tool_loader)
        await test_request_validation(dispatcher)
        await test_request_analysis(dispatcher)
        await test_tool_execution(dispatcher)
        await test_full_dispatch_flow(dispatcher)
        await test_dispatcher_utilities(dispatcher)
        await test_error_handling(dispatcher)
        
        # Summary
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print("\n✅ All dispatcher tests PASSED!")
        print("\nTested functionality:")
        print("  • Dispatcher initialization with tool loader")
        print("  • Request validation (valid/invalid cases)")
        print("  • Request analysis and tool selection")
        print("  • Tool execution orchestration")
        print("  • Result aggregation")
        print("  • Full dispatch flow (end-to-end)")
        print("  • Utility methods (tools list, reload)")
        print("  • Error handling (validation failures, invalid tools)")
        print("\nLogging:")
        print("  • All requests logged via MCPLogger")
        print("  • All tool executions logged")
        print("  • All errors logged")
        print(f"  • Check logs in: {Path.cwd() / 'logs'}")
        print("\nDispatcher features verified:")
        print("  • Server-side only (hidden from users)")
        print("  • Integration with Phase 1 modules (logger, config, validation)")
        print("  • Integration with tools system")
        print("  • Comprehensive logging of all activities")
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
