"""
Test Suite for MCP Server (core/server.py)

Tests the Phase 2 MVP server implementation covering:
- Server initialization and configuration
- Request processing through dispatcher
- Session management (minimal in-memory implementation)
- Error handling (minimal implementation)
- Stdio protocol handling
- Server statistics and monitoring
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, Any

from core.server import MCPServer
from core.dispatcher import Dispatcher
from core.models import RequestMessage, ResponseMessage
from tools.loader import ToolLoader


def print_section(title: str, width: int = 70):
    """Print a formatted section header."""
    print("\n" + "=" * width)
    print(title.upper())
    print("=" * width)


def print_test(test_name: str):
    """Print test name."""
    print(f"\n{test_name}")


def print_success(message: str):
    """Print success message."""
    print(f"   ✓ {message}")


def print_error(message: str):
    """Print error message."""
    print(f"   ✗ {message}")


def print_header():
    """Print test suite header."""
    print("\n" + "╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "MCP SERVER MODULE TEST SUITE".center(68) + "║")
    print("║" + "Phase 2 - Core Server Implementation (MVP)".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")


async def test_server_initialization():
    """Test server initialization and configuration."""
    print_section("TEST 1: SERVER INITIALIZATION")
    
    print_test("1. Creating server with default dispatcher...")
    server = MCPServer()
    print_success(f"Server created: running={server.running}, requests={server.request_count}")
    print_success(f"Session config: timeout={server.session_timeout}min, max={server.max_sessions}")
    print_success(f"Available tools: {server.dispatcher.get_available_tools()}")
    
    print_test("2. Creating server with custom dispatcher...")
    tool_loader = ToolLoader()
    tool_loader.load_tools()
    dispatcher = Dispatcher(tool_loader)
    server2 = MCPServer(dispatcher)
    print_success(f"Server created with custom dispatcher: {len(dispatcher.get_available_tools())} tools")
    
    print_test("3. Checking server stats...")
    stats = server.get_server_stats()
    print_success(f"Stats: {stats}")
    assert stats["running"] == False
    assert stats["total_requests"] == 0
    assert stats["active_sessions"] == 0
    print_success("Server statistics working correctly")
    
    print("\n✅ Server initialization tests passed!")


async def test_session_management():
    """Test minimal session management."""
    print_section("TEST 2: SESSION MANAGEMENT (Minimal Implementation)")
    
    server = MCPServer()
    
    print_test("1. Registering new session...")
    success = server._register_session("session_001", "user_001")
    assert success
    print_success(f"Session registered: active_sessions={len(server.active_sessions)}")
    assert "session_001" in server.active_sessions
    print_success("Session added to active sessions")
    
    print_test("2. Checking session metadata...")
    metadata = server._get_session_info("session_001")
    assert metadata is not None
    print_success(f"Metadata: user={metadata['user_id']}, requests={metadata['request_count']}")
    
    print_test("3. Updating existing session...")
    success = server._register_session("session_001", "user_001")
    assert success
    metadata = server._get_session_info("session_001")
    print_success(f"Session updated: requests={metadata['request_count']}")
    assert metadata['request_count'] == 2
    
    print_test("4. Testing max sessions limit...")
    server.max_sessions = 2
    server._register_session("session_002", "user_002")
    success = server._register_session("session_003", "user_003")
    assert not success
    print_success(f"Max sessions enforced: {len(server.active_sessions)}/{server.max_sessions}")
    
    print_test("5. Testing session cleanup...")
    # Manually set old timestamp
    server.session_metadata["session_001"]["last_activity"] = datetime.now() - timedelta(hours=2)
    cleaned = server._cleanup_expired_sessions()
    print_success(f"Cleaned {cleaned} expired session(s)")
    assert "session_001" not in server.active_sessions
    
    print("\n✅ Session management tests passed!")
    print("   NOTE: This is minimal in-memory implementation.")
    print("   TODO: Dedicated session management module with database persistence.")


async def test_error_response_creation():
    """Test error response creation."""
    print_section("TEST 3: ERROR RESPONSE CREATION (Minimal Implementation)")
    
    server = MCPServer()
    
    print_test("1. Creating error response with error code...")
    error_resp = server._create_error_response(
        "test_session",
        "Something went wrong",
        "TEST_ERROR"
    )
    assert error_resp.session_id == "test_session"
    assert error_resp.error == "Something went wrong"
    assert error_resp.metadata["error_code"] == "TEST_ERROR"
    print_success(f"Error response: {error_resp.response}")
    print_success(f"Error code: {error_resp.metadata['error_code']}")
    
    print_test("2. Creating error response without error code...")
    error_resp2 = server._create_error_response("test_session_2", "Generic error")
    assert error_resp2.metadata["error_code"] == "UNKNOWN_ERROR"
    print_success(f"Default error code applied: {error_resp2.metadata['error_code']}")
    
    print("\n✅ Error response tests passed!")
    print("   NOTE: This is minimal error handling implementation.")
    print("   TODO: Dedicated error handling module with sophisticated strategies.")


async def test_request_processing():
    """Test request processing through dispatcher."""
    print_section("TEST 4: REQUEST PROCESSING THROUGH DISPATCHER")
    
    server = MCPServer()
    
    print_test("1. Processing valid weather request...")
    request_data = {
        "session_id": "test_session_weather",
        "user_id": "test_user_001",
        "query": "What is the weather in London?",
        "metadata": {"test": True}
    }
    response = await server.process_request(request_data)
    print_success(f"Session: {response.session_id}")
    print_success(f"Response: {response.response[:80]}...")
    print_success(f"Tool results: {len(response.tool_results)}")
    assert response.error is None
    assert len(response.tool_results) > 0
    
    print_test("2. Processing valid search request...")
    request_data = {
        "session_id": "test_session_search",
        "user_id": "test_user_002",
        "query": "Search for Python tutorials",
        "metadata": {}
    }
    response = await server.process_request(request_data)
    print_success(f"Response: {response.response[:80]}...")
    assert response.error is None
    
    print_test("3. Processing request with no matching tools...")
    request_data = {
        "session_id": "test_session_no_tools",
        "user_id": "test_user_003",
        "query": "Just a regular message",
        "metadata": {}
    }
    response = await server.process_request(request_data)
    print_success(f"Response: {response.response}")
    assert "no tools" in response.response.lower()
    
    print_test("4. Processing invalid request (missing required field)...")
    request_data = {
        "session_id": "test_session_invalid",
        "user_id": "test_user_004"
        # Missing 'query' field
    }
    response = await server.process_request(request_data)
    print_success(f"Error caught: {response.error[:60]}...")
    assert response.error is not None
    assert "INVALID_REQUEST_FORMAT" in response.metadata.get("error_code", "")
    
    print_test("5. Processing request with invalid session ID...")
    request_data = {
        "session_id": "bad!",  # Too short and invalid chars
        "user_id": "test_user_005",
        "query": "Test query",
        "metadata": {}
    }
    response = await server.process_request(request_data)
    print_success(f"Error caught by dispatcher: {response.error[:60]}...")
    assert response.error is not None
    
    print_test("6. Checking request counter increment...")
    print_success(f"Total requests processed: {server.request_count}")
    assert server.request_count >= 4  # 4 valid requests processed (1 failed Pydantic validation)
    
    print("\n✅ Request processing tests passed!")


async def test_stdio_protocol():
    """Test stdio protocol handling."""
    print_section("TEST 5: STDIO PROTOCOL HANDLING")
    
    server = MCPServer()
    
    print_test("1. Testing ping control message...")
    line = json.dumps({"type": "ping"})
    response = await server.handle_stdio_request(line)
    response_data = json.loads(response)
    assert response_data["type"] == "pong"
    print_success(f"Pong received: {response_data}")
    
    print_test("2. Testing status control message...")
    line = json.dumps({"type": "status"})
    response = await server.handle_stdio_request(line)
    response_data = json.loads(response)
    assert response_data["type"] == "status"
    print_success(f"Status: running={response_data['running']}, sessions={response_data['active_sessions']}")
    
    print_test("3. Testing normal request via stdio...")
    line = json.dumps({
        "session_id": "stdio_session_001",
        "user_id": "stdio_user",
        "query": "What is the weather in Paris?",
        "metadata": {}
    })
    response = await server.handle_stdio_request(line)
    response_data = json.loads(response)
    print_success(f"Response received: {response_data.get('response', '')[:60]}...")
    assert "session_id" in response_data
    
    print_test("4. Testing invalid JSON...")
    line = "not valid json at all"
    response = await server.handle_stdio_request(line)
    response_data = json.loads(response)
    assert response_data.get("error") is not None
    print_success(f"JSON error caught: {response_data['error'][:50]}...")
    
    print_test("5. Testing shutdown control message...")
    assert server.running == False  # Not started yet
    server.running = True  # Simulate running
    line = json.dumps({"type": "shutdown"})
    response = await server.handle_stdio_request(line)
    response_data = json.loads(response)
    assert response_data["type"] == "shutdown_ack"
    assert server.running == False
    print_success(f"Shutdown acknowledged: {response_data['message']}")
    
    print("\n✅ Stdio protocol tests passed!")


async def test_single_request_api():
    """Test single request API (for programmatic usage)."""
    print_section("TEST 6: SINGLE REQUEST API")
    
    server = MCPServer()
    
    print_test("1. Testing run_single_request method...")
    request_data = {
        "session_id": "api_session_001",
        "user_id": "api_user",
        "query": "Search for MCP documentation",
        "metadata": {"api": True}
    }
    response = await server.run_single_request(request_data)
    print_success(f"Response type: {type(response).__name__}")
    print_success(f"Session: {response.session_id}")
    print_success(f"Response: {response.response[:80]}...")
    assert isinstance(response, ResponseMessage)
    
    print_test("2. Testing tool reload via server...")
    initial_tools = server.dispatcher.get_available_tools()
    server.reload_tools()
    reloaded_tools = server.dispatcher.get_available_tools()
    print_success(f"Initial tools: {initial_tools}")
    print_success(f"Reloaded tools: {reloaded_tools}")
    assert initial_tools == reloaded_tools
    
    print("\n✅ Single request API tests passed!")


async def test_session_limits():
    """Test session limit enforcement."""
    print_section("TEST 7: SESSION LIMIT ENFORCEMENT")
    
    server = MCPServer()
    server.max_sessions = 3
    
    print_test("1. Processing requests up to limit...")
    for i in range(3):
        request_data = {
            "session_id": f"limit_session_{i:03d}",
            "user_id": f"limit_user_{i:03d}",
            "query": f"Test query {i}",
            "metadata": {}
        }
        response = await server.process_request(request_data)
        assert response.error is None
        print_success(f"Session {i+1}/3 processed")
    
    print_success(f"Active sessions: {len(server.active_sessions)}/{server.max_sessions}")
    
    print_test("2. Processing request beyond limit...")
    request_data = {
        "session_id": "limit_session_999",
        "user_id": "limit_user_999",
        "query": "This should fail",
        "metadata": {}
    }
    response = await server.process_request(request_data)
    print_success(f"Error response: {response.error[:60]}...")
    assert response.error is not None
    assert "MAX_SESSIONS_EXCEEDED" in response.metadata.get("error_code", "")
    
    print("\n✅ Session limit tests passed!")


async def test_exception_handling():
    """Test exception handling in various scenarios."""
    print_section("TEST 8: EXCEPTION HANDLING")
    
    server = MCPServer()
    
    print_test("1. Testing with malformed request data...")
    # This should trigger ValueError in Pydantic validation
    request_data = {
        "session_id": 12345,  # Should be string
        "user_id": "test_user",
        "query": "Test",
        "metadata": {}
    }
    response = await server.process_request(request_data)
    print_success(f"Error handled: {response.error[:50]}...")
    assert response.error is not None
    
    print_test("2. Testing stdio handler with exception...")
    line = json.dumps({
        "session_id": "exception_test",
        "user_id": "test_user",
        "query": "Test query",
        "metadata": {}
    })
    try:
        response = await server.handle_stdio_request(line)
        response_data = json.loads(response)
        print_success(f"Request handled gracefully")
    except Exception as e:
        print_error(f"Unexpected exception: {e}")
        raise
    
    print("\n✅ Exception handling tests passed!")


async def test_integration():
    """Test full integration with dispatcher and tools."""
    print_section("TEST 9: FULL INTEGRATION TEST")
    
    server = MCPServer()
    
    print_test("1. Processing weather request end-to-end...")
    request_data = {
        "session_id": "integration_session_001",
        "user_id": "integration_user",
        "query": "What is the weather in Tokyo?",
        "metadata": {"source": "integration_test"}
    }
    response = await server.process_request(request_data)
    print_success(f"Session: {response.session_id}")
    print_success(f"Response: {response.response[:100]}...")
    print_success(f"Tool results: {len(response.tool_results)}")
    if response.metadata:
        print_success(f"Metadata keys: {list(response.metadata.keys())}")
    assert response.error is None
    assert len(response.tool_results) > 0
    assert response.tool_results[0].tool_name == "get_weather"
    
    print_test("2. Processing search request end-to-end...")
    request_data = {
        "session_id": "integration_session_002",
        "user_id": "integration_user",
        "query": "Search for asyncio documentation",
        "metadata": {}
    }
    response = await server.process_request(request_data)
    print_success(f"Response: {response.response[:100]}...")
    assert response.error is None
    assert len(response.tool_results) > 0
    assert response.tool_results[0].tool_name == "web_search"
    
    print_test("3. Checking session persistence across requests...")
    metadata = server._get_session_info("integration_session_001")
    print_success(f"Session 1 requests: {metadata['request_count']}")
    metadata2 = server._get_session_info("integration_session_002")
    print_success(f"Session 2 requests: {metadata2['request_count']}")
    
    print_test("4. Checking server stats...")
    stats = server.get_server_stats()
    print_success(f"Total requests: {stats['total_requests']}")
    print_success(f"Active sessions: {stats['active_sessions']}")
    print_success(f"Available tools: {stats['available_tools']}")
    
    print("\n✅ Integration tests passed!")


async def run_all_tests():
    """Run all test suites."""
    print_header()
    
    print_section("SETTING UP TEST ENVIRONMENT")
    print("✓ Importing modules")
    print("✓ Tools loaded")
    
    # Run all tests
    await test_server_initialization()
    await test_session_management()
    await test_error_response_creation()
    await test_request_processing()
    await test_stdio_protocol()
    await test_single_request_api()
    await test_session_limits()
    await test_exception_handling()
    await test_integration()
    
    # Print summary
    print_section("TEST SUMMARY")
    print("\n✅ All server tests PASSED!")
    print("\nTested functionality:")
    print("  • Server initialization and configuration")
    print("  • Minimal session management (in-memory)")
    print("  • Minimal error handling and response creation")
    print("  • Request processing through dispatcher")
    print("  • Stdio protocol (ping, status, shutdown)")
    print("  • Single request API for programmatic usage")
    print("  • Session limit enforcement")
    print("  • Exception handling")
    print("  • Full integration with dispatcher and tools")
    
    print("\nServer characteristics:")
    print("  • MVP implementation - minimal but functional")
    print("  • No logging - delegates to dispatcher")
    print("  • In-memory session management")
    print("  • Basic error handling")
    
    print("\nFuture enhancements (noted in PACKAGE_ARCHITECTURE.txt):")
    print("  • Dedicated error handling module")
    print("  • Dedicated session management module + database")
    print("  • HTTP/WebSocket support")
    print("  • Request queuing and rate limiting")
    print("  • Advanced monitoring and health checks")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
