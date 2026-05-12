# Tests

This directory contains the test suite for Agentic Audio Vision Platform v3.0.

## Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=html

# Run specific test file
pytest tests/test_vision.py -v
```

## Test Structure

| File | Description |
|------|-------------|
| `test_vision.py` | ImageService, VisionService, MultimodalAgent tests |
| `test_api.py` | API endpoint integration tests |
| `test_crypto.py` | Encryption and security tests |
| `test_auth.py` | Authentication and licensing tests |

## Test Categories

- **Unit Tests**: Test individual services and functions
- **Integration Tests**: Test API endpoints and database operations
- **Security Tests**: Test encryption, validation, and access control

## Coverage Goals

- ImageService: 90%+
- VisionService: 85%+
- MultimodalAgent: 80%+
- API Endpoints: 85%+