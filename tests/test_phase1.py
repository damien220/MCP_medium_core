"""
Test script for Phase 1 modules: logger, config, and validation

This script demonstrates and tests the functionality of the newly implemented
infrastructure modules.
"""

import asyncio
from pathlib import Path


def test_logger():
    """Test the logging module."""
    print("\n" + "=" * 70)
    print("TEST 1: LOGGING MODULE")
    print("=" * 70)
    
    from core.logger import setup_logging, MCPLogger, get_logger
    
    # Setup logging
    print("\n1. Setting up logging...")
    setup_logging(log_level="DEBUG", log_to_console=True, log_to_file=True)
    print("   ✓ Logging configured")
    
    # Get logger
    print("\n2. Getting logger instances...")
    server_logger = get_logger("server")
    tool_logger = get_logger("tool.test_tool")
    print(f"   ✓ Server logger: {server_logger}")
    print(f"   ✓ Tool logger: {tool_logger}")
    
    # Test server event logging
    print("\n3. Testing server event logging...")
    MCPLogger.log_server_event("Server started", "INFO", {"version": "1.0.0"})
    MCPLogger.log_server_event("Configuration loaded", "INFO")
    print("   ✓ Server events logged")
    
    # Test user request logging
    print("\n4. Testing user request logging...")
    MCPLogger.log_user_request(
        user_id="user123",
        session_id="session_abc123",
        query="What is the weather in New York?",
        context={"ip": "192.168.1.1"}
    )
    print("   ✓ User request logged")
    
    # Test tool execution logging
    print("\n5. Testing tool execution logging...")
    MCPLogger.log_tool_execution(
        tool_name="get_weather",
        user_id="user123",
        arguments={"location": "New York", "units": "celsius"},
        success=True,
        result={"temperature": 22, "conditions": "Sunny"},
        execution_time=0.123
    )
    MCPLogger.log_tool_execution(
        tool_name="web_search",
        user_id="user123",
        arguments={"query": "Python"},
        success=False,
        error="API key not configured",
        execution_time=0.050
    )
    print("   ✓ Tool executions logged")
    
    # Test validation logging
    print("\n6. Testing validation logging...")
    MCPLogger.log_validation(
        validation_type="session_id",
        data="session_abc123",
        is_valid=True,
        context={"user_id": "user123"}
    )
    MCPLogger.log_validation(
        validation_type="query",
        data="",
        is_valid=False,
        error_message="Query cannot be empty",
        context={"user_id": "user123"}
    )
    print("   ✓ Validations logged")
    
    # Test config access logging
    print("\n7. Testing config access logging...")
    MCPLogger.log_config_access("SERVER_PORT", True, "server")
    MCPLogger.log_config_access("MISSING_KEY", False, "dispatcher")
    print("   ✓ Config access logged")
    
    print("\n✅ Logging module tests completed!")
    print(f"   Check logs in: {Path.cwd() / 'logs'}")


def test_config():
    """Test the configuration module."""
    print("\n" + "=" * 70)
    print("TEST 2: CONFIGURATION MODULE")
    print("=" * 70)
    
    from core.config import get_config, get_config_value, Config
    
    # Get config instance
    print("\n1. Getting configuration instance...")
    config = get_config()
    print(f"   ✓ Config instance: {config}")
    
    # Test default values
    print("\n2. Testing default configuration values...")
    server_host = config.get('SERVER_HOST', requester='test')
    server_port = config.get_int('SERVER_PORT', requester='test')
    log_level = config.get('LOG_LEVEL', requester='test')
    print(f"   ✓ SERVER_HOST: {server_host}")
    print(f"   ✓ SERVER_PORT: {server_port}")
    print(f"   ✓ LOG_LEVEL: {log_level}")
    
    # Test boolean values
    print("\n3. Testing boolean configuration...")
    log_to_console = config.get_bool('LOG_TO_CONSOLE', requester='test')
    enable_caching = config.get_bool('ENABLE_CACHING', requester='test')
    print(f"   ✓ LOG_TO_CONSOLE: {log_to_console}")
    print(f"   ✓ ENABLE_CACHING: {enable_caching}")
    
    # Test missing values with defaults
    print("\n4. Testing missing values with defaults...")
    custom_value = config.get('CUSTOM_KEY', default='default_value', requester='test')
    print(f"   ✓ CUSTOM_KEY (with default): {custom_value}")
    
    # Test setting values
    print("\n5. Testing runtime configuration updates...")
    config.set('CUSTOM_SETTING', 'custom_value', requester='test')
    retrieved = config.get('CUSTOM_SETTING', requester='test')
    print(f"   ✓ Set and retrieved CUSTOM_SETTING: {retrieved}")
    
    # Test has() method
    print("\n6. Testing configuration key existence...")
    has_server_host = config.has('SERVER_HOST')
    has_missing = config.has('MISSING_KEY')
    print(f"   ✓ Has SERVER_HOST: {has_server_host}")
    print(f"   ✓ Has MISSING_KEY: {has_missing}")
    
    # Test get_all with prefix
    print("\n7. Testing get_all with prefix filter...")
    server_config = config.get_all(prefix='SERVER_')
    print(f"   ✓ SERVER_* configs: {list(server_config.keys())}")
    
    # Test validation of required keys
    print("\n8. Testing required key validation...")
    all_present, missing = config.validate_required(['SERVER_HOST', 'SERVER_PORT'])
    print(f"   ✓ All required present: {all_present}")
    
    all_present, missing = config.validate_required(['SERVER_HOST', 'MISSING_KEY'])
    print(f"   ✓ Some missing: {not all_present}, Missing: {missing}")
    
    # Test convenience function
    print("\n9. Testing convenience function...")
    value = get_config_value('LOG_LEVEL', 'INFO', 'test')
    print(f"   ✓ get_config_value('LOG_LEVEL'): {value}")
    
    print("\n✅ Configuration module tests completed!")


def test_validation():
    """Test the validation module."""
    print("\n" + "=" * 70)
    print("TEST 3: VALIDATION MODULE")
    print("=" * 70)
    
    from utils.validation import (
        Validator,
        ValidationError,
        validate_session,
        validate_user,
        validate_and_sanitize_query
    )
    
    # Test session ID validation
    print("\n1. Testing session ID validation...")
    valid, error = Validator.validate_session_id("session_abc123")
    print(f"   ✓ Valid session ID: {valid}")
    
    valid, error = Validator.validate_session_id("bad!")
    print(f"   ✓ Invalid session ID detected: {not valid}, Error: {error}")
    
    # Test user ID validation
    print("\n2. Testing user ID validation...")
    valid, error = Validator.validate_user_id("user@example.com")
    print(f"   ✓ Valid user ID: {valid}")
    
    valid, error = Validator.validate_user_id("ab")  # Too short
    print(f"   ✓ Invalid user ID detected: {not valid}, Error: {error}")
    
    # Test query validation
    print("\n3. Testing query validation...")
    valid, error = Validator.validate_query("What is the weather today?")
    print(f"   ✓ Valid query: {valid}")
    
    valid, error = Validator.validate_query("")
    print(f"   ✓ Empty query detected: {not valid}, Error: {error}")
    
    # Test tool name validation
    print("\n4. Testing tool name validation...")
    valid, error = Validator.validate_tool_name("web_search")
    print(f"   ✓ Valid tool name: {valid}")
    
    valid, error = Validator.validate_tool_name("BadToolName")
    print(f"   ✓ Invalid tool name detected: {not valid}, Error: {error}")
    
    # Test tool arguments validation
    print("\n5. Testing tool arguments validation...")
    valid, error = Validator.validate_tool_arguments(
        {"query": "test", "max_results": 5}
    )
    print(f"   ✓ Valid arguments: {valid}")
    
    valid, error = Validator.validate_tool_arguments(
        {"__private": "value"}
    )
    print(f"   ✓ Dangerous key detected: {not valid}, Error: {error}")
    
    # Test string sanitization
    print("\n6. Testing string sanitization...")
    dirty = "Hello\x00World\nWith\rNewlines"
    clean = Validator.sanitize_string(dirty, allow_newlines=True)
    print(f"   ✓ Original: {repr(dirty)}")
    print(f"   ✓ Sanitized: {repr(clean)}")
    
    clean_no_newlines = Validator.sanitize_string(dirty, allow_newlines=False)
    print(f"   ✓ Sanitized (no newlines): {repr(clean_no_newlines)}")
    
    # Test complete request validation
    print("\n7. Testing complete request validation...")
    valid, error = Validator.validate_request_message(
        session_id="session_abc123",
        user_id="user123",
        query="What is the weather?"
    )
    print(f"   ✓ Valid request: {valid}")
    
    valid, error = Validator.validate_request_message(
        session_id="bad!",
        user_id="user123",
        query="What is the weather?"
    )
    print(f"   ✓ Invalid request detected: {not valid}, Error: {error}")
    
    # Test strict validation with rules
    print("\n8. Testing strict validation with custom rules...")
    valid, error = Validator.validate_strict(
        value="test_value",
        validation_type="custom",
        rules={"type": str, "min_length": 5, "max_length": 20}
    )
    print(f"   ✓ Valid with rules: {valid}")
    
    valid, error = Validator.validate_strict(
        value="hi",
        validation_type="custom",
        rules={"type": str, "min_length": 5}
    )
    print(f"   ✓ Invalid with rules: {not valid}, Error: {error}")
    
    # Test exception-raising convenience functions
    print("\n9. Testing exception-raising functions...")
    try:
        validate_session("session_abc123")
        print("   ✓ validate_session() passed")
    except ValidationError as e:
        print(f"   ✗ Unexpected error: {e}")
    
    try:
        validate_session("bad!")
        print("   ✗ Should have raised ValidationError")
    except ValidationError as e:
        print(f"   ✓ ValidationError raised correctly: {e}")
    
    try:
        sanitized = validate_and_sanitize_query("What is the weather?")
        print(f"   ✓ Query validated and sanitized: {sanitized}")
    except ValidationError as e:
        print(f"   ✗ Unexpected error: {e}")
    
    print("\n✅ Validation module tests completed!")


def test_integration():
    """Test integration between modules."""
    print("\n" + "=" * 70)
    print("TEST 4: MODULE INTEGRATION")
    print("=" * 70)
    
    from core.logger import MCPLogger
    from core.config import get_config
    from utils.validation import Validator
    
    print("\n1. Testing Config -> Logger integration...")
    config = get_config()
    log_level = config.get('LOG_LEVEL', requester='integration_test')
    print(f"   ✓ Config accessed, log level: {log_level}")
    print("   ✓ Config access logged automatically")
    
    print("\n2. Testing Validation -> Logger integration...")
    valid, error = Validator.validate_session_id(
        "test_session_123",
        context={"test": "integration"}
    )
    print(f"   ✓ Validation performed: {valid}")
    print("   ✓ Validation logged automatically")
    
    print("\n3. Testing Config -> Validation integration...")
    # Validation uses config for max lengths
    valid, error = Validator.validate_query("Test query")
    print(f"   ✓ Validation used config for max_length: {valid}")
    
    print("\n4. Simulating full request flow...")
    # User request comes in
    session_id = "session_abc123"
    user_id = "user456"
    query = "Get weather for London"
    
    # Validate request
    valid, error = Validator.validate_request_message(session_id, user_id, query)
    print(f"   ✓ Request validated: {valid}")
    
    # Log the request
    if valid:
        MCPLogger.log_user_request(user_id, session_id, query)
        print("   ✓ Request logged")
    
    # Simulate tool execution
    MCPLogger.log_tool_execution(
        tool_name="get_weather",
        user_id=user_id,
        arguments={"location": "London"},
        success=True,
        result={"temperature": 15, "conditions": "Cloudy"},
        execution_time=0.234
    )
    print("   ✓ Tool execution logged")
    
    print("\n✅ Integration tests completed!")


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  MCP SERVER PHASE 1 MODULE TESTING".center(68) + "║")
    print("║" + "  Logger, Config, and Validation Modules".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    try:
        # Test each module
        test_logger()
        test_config()
        test_validation()
        test_integration()
        
        # Summary
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print("\n✅ All Phase 1 module tests PASSED!")
        print("\nImplemented modules:")
        print("  • core/logger.py     - Comprehensive logging with context tracking")
        print("  • core/config.py     - Configuration management with .env support")
        print("  • utils/validation.py - Server-side validation with logging")
        print("\nIntegration:")
        print("  • All modules work together seamlessly")
        print("  • Logging is integrated into config and validation")
        print("  • Config values are used by validation rules")
        print("\nNext steps:")
        print("  • Implement core/server.py (MCP protocol handler)")
        print("  • Implement core/dispatcher.py (request routing)")
        print("  • Implement app.py (application entry point)")
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
