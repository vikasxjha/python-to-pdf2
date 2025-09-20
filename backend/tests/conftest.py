"""
Test configuration and fixtures.
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_python_code():
    """Sample Python code for testing."""
    return '''def hello_world():
    """A simple hello world function."""
    message = "Hello, World!"
    print(message)
    return message

if __name__ == "__main__":
    result = hello_world()
    print(f"Function returned: {result}")
'''


@pytest.fixture
def invalid_python_code():
    """Invalid Python code for testing."""
    return '''def broken_function(
    print("This is missing a closing parenthesis"
    return "broken"
'''


@pytest.fixture
def large_python_code():
    """Large Python code for testing size limits."""
    base_code = '''def function_{}():
    """Function number {}."""
    value = {} * 2
    print(f"Result: {{value}}")
    return value

'''
    
    # Generate code with many functions
    code_parts = []
    for i in range(1000):
        code_parts.append(base_code.format(i, i, i))
    
    return ''.join(code_parts)