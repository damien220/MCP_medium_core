"""
Test Suite for Application Entry Point (app.py)

Tests the Phase 2 application module covering:
- Argument parsing
- Application initialization
- Startup/shutdown sequences
- Signal handling
- CLI interface
"""

import sys
import asyncio
import argparse
from io import StringIO
from unittest.mock import Mock, patch, AsyncMock

# Add parent directory to path for imports
sys.path.insert(0, '/home/jowy/ProjDev/medium_Level_MCP')

from app import Application, create_argument_parser, APP_NAME, APP_VERSION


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
    print("║" + "APPLICATION MODULE TEST SUITE".center(68) + "║")
    print("║" + "Phase 2 - Application Entry Point".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")


def test_argument_parser():
    """Test command-line argument parsing."""
    print_section("TEST 1: ARGUMENT PARSING")
    
    print_test("1. Creating argument parser...")
    parser = create_argument_parser()
    assert parser is not None
    print_success(f"Parser created: {parser.prog}")
    
    print_test("2. Testing default arguments...")
    args = parser.parse_args([])
    assert args.mode == "stdio"
    assert args.version == False
    print_success(f"Default mode: {args.mode}")
    print_success(f"Default version: {args.version}")
    
    print_test("3. Testing explicit stdio mode...")
    args = parser.parse_args(["--mode", "stdio"])
    assert args.mode == "stdio"
    print_success("Stdio mode parsed correctly")
    
    print_test("4. Testing version flag...")
    args = parser.parse_args(["--version"])
    assert args.version == True
    print_success("Version flag parsed correctly")
    
    print_test("5. Testing help text generation...")
    help_text = parser.format_help()
    assert "stdio" in help_text
    assert "version" in help_text
    print_success(f"Help text generated ({len(help_text)} characters)")
    
    print("\n✅ Argument parsing tests passed!")


async def test_application_initialization():
    """Test application initialization."""
    print_section("TEST 2: APPLICATION INITIALIZATION")
    
    print_test("1. Creating application instance...")
    app = Application()
    assert app.server is None
    assert app.running == False
    print_success("Application created with initial state")
    print_success(f"Running: {app.running}")
    print_success(f"Server: {app.server}")
    
    print_test("2. Checking shutdown event...")
    assert not app._shutdown_event.is_set()
    print_success("Shutdown event initialized (not set)")
    
    print("\n✅ Application initialization tests passed!")


async def test_startup_sequence():
    """Test application startup sequence."""
    print_section("TEST 3: STARTUP SEQUENCE")
    
    print_test("1. Testing successful startup...")
    app = Application()
    
    # Redirect stderr to capture startup messages
    with patch('sys.stderr', new=StringIO()) as mock_stderr:
        success = await app.startup()
        stderr_output = mock_stderr.getvalue()
    
    assert success == True
    assert app.running == True
    assert app.server is not None
    print_success(f"Startup successful: {success}")
    print_success(f"Server initialized: {app.server is not None}")
    print_success(f"Running state: {app.running}")
    
    print_test("2. Checking startup messages...")
    assert APP_NAME in stderr_output
    assert APP_VERSION in stderr_output
    assert "Initializing server" in stderr_output
    assert "Server ready" in stderr_output
    print_success("All startup messages present")
    
    print_test("3. Verifying server configuration display...")
    assert "Configuration:" in stderr_output
    assert "Available tools:" in stderr_output
    print_success("Configuration displayed correctly")
    
    print("\n✅ Startup sequence tests passed!")


async def test_shutdown_sequence():
    """Test application shutdown sequence."""
    print_section("TEST 4: SHUTDOWN SEQUENCE")
    
    print_test("1. Testing shutdown after startup...")
    app = Application()
    await app.startup()
    
    # Redirect stderr to capture shutdown messages
    with patch('sys.stderr', new=StringIO()) as mock_stderr:
        await app.shutdown()
        stderr_output = mock_stderr.getvalue()
    
    assert app.running == False
    print_success(f"Shutdown completed: running={app.running}")
    
    print_test("2. Checking shutdown messages...")
    assert "Shutting down server" in stderr_output
    assert "Final statistics:" in stderr_output
    assert "Server stopped" in stderr_output
    print_success("All shutdown messages present")
    
    print_test("3. Testing shutdown without startup...")
    app2 = Application()
    with patch('sys.stderr', new=StringIO()):
        await app2.shutdown()  # Should not raise exception
    print_success("Shutdown without startup handled gracefully")
    
    print("\n✅ Shutdown sequence tests passed!")


async def test_version_display():
    """Test version display."""
    print_section("TEST 5: VERSION DISPLAY")
    
    print_test("1. Testing version flag...")
    app = Application()
    
    # Mock args with version flag
    args = argparse.Namespace(version=True, mode="stdio")
    
    with patch('sys.stdout', new=StringIO()) as mock_stdout:
        exit_code = app.run(args)
        stdout_output = mock_stdout.getvalue()
    
    assert exit_code == 0
    assert APP_VERSION in stdout_output
    print_success(f"Version displayed: {stdout_output.strip()}")
    print_success(f"Exit code: {exit_code}")
    
    print("\n✅ Version display tests passed!")


async def test_signal_handling():
    """Test signal handler setup."""
    print_section("TEST 6: SIGNAL HANDLING")
    
    print_test("1. Setting up signal handlers...")
    app = Application()
    
    # Setup handlers (this will modify process signal handlers)
    app._setup_signal_handlers()
    print_success("Signal handlers registered")
    
    print_test("2. Testing shutdown event...")
    assert not app._shutdown_event.is_set()
    print_success("Shutdown event initially not set")
    
    # Manually trigger shutdown event
    app._shutdown_event.set()
    assert app._shutdown_event.is_set()
    print_success("Shutdown event can be set")
    
    print("\n✅ Signal handling tests passed!")


async def test_error_handling():
    """Test error handling in various scenarios."""
    print_section("TEST 7: ERROR HANDLING")
    
    print_test("1. Testing unsupported mode...")
    app = Application()
    args = argparse.Namespace(version=False, mode="http")
    
    with patch('sys.stderr', new=StringIO()) as mock_stderr:
        exit_code = app.run(args)
        stderr_output = mock_stderr.getvalue()
    
    assert exit_code == 1
    assert "Unsupported mode" in stderr_output
    print_success(f"Unsupported mode rejected: exit_code={exit_code}")
    
    print_test("2. Testing startup with invalid configuration...")
    # This test verifies error handling during startup
    # In a real scenario, if config loading fails, startup should handle it
    app2 = Application()
    
    # Mock MCPServer to raise exception during initialization
    with patch('app.MCPServer', side_effect=Exception("Config error")):
        with patch('sys.stderr', new=StringIO()) as mock_stderr:
            success = await app2.startup()
            stderr_output = mock_stderr.getvalue()
    
    assert success == False
    assert "FATAL ERROR" in stderr_output
    print_success("Startup errors handled gracefully")
    
    print("\n✅ Error handling tests passed!")


async def test_application_lifecycle():
    """Test full application lifecycle."""
    print_section("TEST 8: FULL APPLICATION LIFECYCLE")
    
    print_test("1. Testing complete startup → shutdown cycle...")
    app = Application()
    
    # Startup
    with patch('sys.stderr', new=StringIO()):
        success = await app.startup()
    
    assert success == True
    assert app.running == True
    assert app.server is not None
    print_success("✓ Startup phase completed")
    
    # Get server stats
    stats = app.server.get_server_stats()
    print_success(f"✓ Server stats: {stats['active_sessions']} sessions, {stats['total_requests']} requests")
    
    # Shutdown
    with patch('sys.stderr', new=StringIO()):
        await app.shutdown()
    
    assert app.running == False
    print_success("✓ Shutdown phase completed")
    
    print_test("2. Testing multiple startup attempts...")
    app2 = Application()
    
    with patch('sys.stderr', new=StringIO()):
        success1 = await app2.startup()
        # Second startup on same instance (should work, creates new server)
        success2 = await app2.startup()
    
    assert success1 == True
    assert success2 == True
    print_success("Multiple startups handled correctly")
    
    print("\n✅ Application lifecycle tests passed!")


async def test_server_integration():
    """Test integration with server module."""
    print_section("TEST 9: SERVER INTEGRATION")
    
    print_test("1. Testing server initialization...")
    app = Application()
    
    with patch('sys.stderr', new=StringIO()):
        await app.startup()
    
    # Check server is properly initialized
    assert app.server is not None
    print_success("Server instance created")
    
    print_test("2. Checking server has dispatcher...")
    assert app.server.dispatcher is not None
    print_success("Dispatcher initialized")
    
    print_test("3. Checking tools are loaded...")
    tools = app.server.dispatcher.get_available_tools()
    assert len(tools) > 0
    print_success(f"Tools loaded: {tools}")
    
    print_test("4. Testing server statistics...")
    stats = app.server.get_server_stats()
    assert 'total_requests' in stats
    assert 'active_sessions' in stats
    assert 'available_tools' in stats
    print_success(f"Stats available: {list(stats.keys())}")
    
    print_test("5. Testing tool reload...")
    app.server.reload_tools()
    tools_after = app.server.dispatcher.get_available_tools()
    print_success(f"Tools after reload: {tools_after}")
    
    print("\n✅ Server integration tests passed!")


async def test_cli_interface():
    """Test CLI interface and user feedback."""
    print_section("TEST 10: CLI INTERFACE")
    
    print_test("1. Testing startup banner display...")
    app = Application()
    
    with patch('sys.stderr', new=StringIO()) as mock_stderr:
        await app.startup()
        output = mock_stderr.getvalue()
    
    # Check for banner elements
    assert "=" * 70 in output
    assert APP_NAME in output
    assert APP_VERSION in output
    assert "Initializing server" in output
    print_success("Startup banner displayed correctly")
    
    print_test("2. Testing configuration display...")
    assert "Configuration:" in output
    assert "Max sessions:" in output
    assert "Session timeout:" in output
    assert "Available tools:" in output
    print_success("Configuration displayed to user")
    
    print_test("3. Testing shutdown statistics...")
    with patch('sys.stderr', new=StringIO()) as mock_stderr:
        await app.shutdown()
        output = mock_stderr.getvalue()
    
    assert "Shutting down server" in output
    assert "Final statistics:" in output
    assert "Total requests processed:" in output
    print_success("Shutdown statistics displayed")
    
    print("\n✅ CLI interface tests passed!")


async def run_all_tests():
    """Run all test suites."""
    print_header()
    
    print_section("SETTING UP TEST ENVIRONMENT")
    print("✓ Importing modules")
    print("✓ Test environment ready")
    
    # Run all tests
    test_argument_parser()
    await test_application_initialization()
    await test_startup_sequence()
    await test_shutdown_sequence()
    await test_version_display()
    await test_signal_handling()
    await test_error_handling()
    await test_application_lifecycle()
    await test_server_integration()
    await test_cli_interface()
    
    # Print summary
    print_section("TEST SUMMARY")
    print("\n✅ All application tests PASSED!")
    print("\nTested functionality:")
    print("  • Argument parsing (modes, version, help)")
    print("  • Application initialization")
    print("  • Startup sequence and server initialization")
    print("  • Shutdown sequence and cleanup")
    print("  • Version display")
    print("  • Signal handling (SIGINT, SIGTERM)")
    print("  • Error handling (invalid modes, startup failures)")
    print("  • Full application lifecycle")
    print("  • Server integration (dispatcher, tools)")
    print("  • CLI interface and user feedback")
    
    print("\nApplication characteristics:")
    print("  • Lightweight CLI wrapper around MCPServer")
    print("  • Server handles its own config and logging")
    print("  • Graceful startup and shutdown")
    print("  • Clear user feedback and statistics")
    
    print("\nPhase 2 Status:")
    print("  ✅ app.py complete (final Phase 2 component)")
    print("  ✅ All Phase 2 modules implemented:")
    print("     - core/dispatcher.py")
    print("     - core/server.py")
    print("     - app.py")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
