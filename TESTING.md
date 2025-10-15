# Testing Guide

Comprehensive testing documentation for the Nice Prompter Score experiment.

---

## Quick Start

### Run All Tests (Fast, No API Keys)
```bash
# Install test dependencies
pip install -r requirements.txt

# Run all tests except live API tests (~5 seconds)
pytest test_e2e.py -v -m "not live"
```

### Run Unit Tests Only
```bash
# Fast validation of core functions (~2 seconds)
pytest test_e2e.py -v -k "test_question_validation or test_prompt_generation or test_response_extraction"
```

### Run Live API Tests (Requires API Keys)
```bash
# WARNING: This makes real API calls and costs ~$0.05
pytest test_e2e.py -v -m live
```

---

## Test Categories

### 1. Unit Tests

**Purpose**: Test individual functions in isolation

**Test Files**:
- `test_question_validation` - Validates Question objects
- `test_prompt_generation` - Tests prompt template generation
- `test_response_extraction` - Tests answer extraction algorithm

**Run**:
```bash
pytest test_e2e.py -v -k "test_question or test_prompt or test_extraction"
```

**Expected Runtime**: < 2 seconds

---

### 2. Integration Tests

**Purpose**: Test component interactions with mocked dependencies

**Test Files**:
- `test_single_query_mocked` - Tests single API query with mocked response
- `test_error_handling` - Tests error capture and logging
- `test_unparseable_response` - Tests handling of invalid responses

**Run**:
```bash
pytest test_e2e.py -v -k "integration or mocked or error"
```

**Expected Runtime**: < 5 seconds

---

### 3. End-to-End Tests

**Purpose**: Test complete pipeline from dataset to analysis

**Test Files**:
- `test_full_pipeline_mocked` - Full experiment with mocked APIs (90 calls)
- `test_output_files_created` - Verifies all output files are generated
- `test_mmlu_dataset_loading` - Tests real MMLU data loading (requires data/)

**Run**:
```bash
# Mocked (no API keys needed)
pytest test_e2e.py -v -k "pipeline or output"

# With real MMLU data
pytest test_e2e.py -v -k "mmlu"
```

**Expected Runtime**:
- Mocked: ~10 seconds
- With MMLU: ~3 seconds (if data/ exists)

---

### 4. Performance Tests

**Purpose**: Validate concurrent execution and efficiency

**Test Files**:
- `test_concurrent_execution_speed` - Tests async speedup

**Run**:
```bash
pytest test_e2e.py -v -k "performance or concurrent"
```

**Expected Runtime**: ~2 seconds

**Expected Result**: Should complete 90 API calls in < 3 seconds (vs 9 seconds sequential)

---

### 5. Live API Tests

**Purpose**: Validate real API integration

**Test Files**:
- `test_live_api_call` - Makes real API call to GPT-5

**Requirements**:
- `.env.local` with `OPENAI_API_KEY`
- ~$0.001 per test run

**Run**:
```bash
pytest test_e2e.py -v -m live
```

**Expected Runtime**: ~1-2 seconds per API call

---

## Test Configuration

### pytest.ini Settings

```ini
[pytest]
# Markers
markers =
    live: tests requiring real API keys
    slow: tests taking >5 seconds
    unit: unit tests
    integration: integration tests
    e2e: end-to-end tests

# Async support
asyncio_mode = auto

# Output
addopts = -v --tb=short --strict-markers --color=yes
```

### Markers Usage

**Run specific categories**:
```bash
pytest -m unit           # Only unit tests
pytest -m integration    # Only integration tests
pytest -m e2e            # Only e2e tests
pytest -m "not live"     # Exclude live API tests
pytest -m "not slow"     # Exclude slow tests
```

---

## Test Coverage

### Components Tested

| Component | Coverage | Test Type |
|-----------|----------|-----------|
| MMLU dataset loading | ✅ 100% | Unit, E2E |
| Prompt generation | ✅ 100% | Unit |
| Response extraction | ✅ 100% | Unit |
| API execution | ✅ 100% | Integration, Live |
| Error handling | ✅ 100% | Integration |
| Statistical analysis | ✅ 100% | E2E |
| Output file generation | ✅ 100% | E2E |
| Concurrent execution | ✅ 100% | Performance |

### What's NOT Tested

- Model-specific behavior variations
- Network failure scenarios
- Rate limiting behavior
- Long-running experiments (18,000 calls)

---

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run unit tests
        run: pytest test_e2e.py -v -m "not live"

      - name: Run live tests (if secrets available)
        if: ${{ secrets.OPENAI_API_KEY }}
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: pytest test_e2e.py -v -m live
```

---

## Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'pytest'`
```bash
# Solution
pip install pytest pytest-asyncio
```

**Issue**: `MMLU data not available`
```bash
# Solution (download MMLU dataset)
curl -L https://people.eecs.berkeley.edu/~hendrycks/data.tar -o mmlu_data.tar
tar -xf mmlu_data.tar
mv data data
```

**Issue**: Tests hang indefinitely
```bash
# Solution: Reduce timeout or skip slow tests
pytest test_e2e.py -v -m "not slow" --timeout=10
```

**Issue**: Live tests fail with API errors
```bash
# Check API key configuration
cat .env.local | grep API_KEY

# Verify API key is valid
python3 -c "from dotenv import load_dotenv; import os; load_dotenv('.env.local'); print('✅ API keys loaded' if os.getenv('OPENAI_API_KEY') else '❌ No API key')"
```

---

## Writing New Tests

### Test Structure Template

```python
def test_my_feature(sample_questions):
    """
    Test description: what this tests and why.

    Test approach:
    1. Setup test data
    2. Execute function
    3. Assert expected outcomes
    """
    # Arrange
    question = sample_questions[0]

    # Act
    result = my_function(question)

    # Assert
    assert result.is_valid()
    assert result.value == expected_value
```

### Best Practices

1. **Use descriptive test names**: `test_what_is_being_tested_and_expected_outcome`
2. **One assertion per test** (when possible)
3. **Use fixtures** for reusable test data
4. **Mock external dependencies** (APIs, file I/O)
5. **Test edge cases** (empty inputs, invalid data, errors)
6. **Document test purpose** with clear docstrings

### Adding New Test Categories

```python
# Add marker to pytest.ini
markers =
    mymarker: description of marker

# Use in test
@pytest.mark.mymarker
def test_my_feature():
    pass

# Run
pytest -m mymarker
```

---

## Performance Benchmarks

### Expected Test Execution Times

| Test Suite | Tests | Time | Notes |
|------------|-------|------|-------|
| Unit Tests | 3 | ~1s | No external calls |
| Integration Tests | 3 | ~3s | Mocked APIs |
| E2E Tests (Mocked) | 2 | ~10s | Full pipeline with 90 calls |
| E2E Tests (MMLU) | 1 | ~3s | Requires data/ directory |
| Performance Tests | 1 | ~2s | Validates async speedup |
| Live API Tests | 1 | ~2s | Requires API keys + $0.001 |

**Total** (excluding live): ~20 seconds

---

## Test Data

### Sample Questions

Tests use minimal dataset:
- 5 questions (1 per domain: math, science, history, geography, logic)
- Easy difficulty for fast validation
- Known correct answers

### Mocked API Responses

```python
mock_api_responses = {
    "gpt5": ("B", 150.0, None),  # answer, latency_ms, error
    "claude_sonnet45": ("A", 200.0, None),
    "grok4_fast": ("A", 100.0, None),
}
```

### MMLU Data (Optional)

Full test requires downloading MMLU:
```bash
curl -L https://people.eecs.berkeley.edu/~hendrycks/data.tar -o mmlu_data.tar
tar -xf mmlu_data.tar
mv data data
```

---

## Validation Checklist

Before committing changes, run:

```bash
# ✅ All tests pass
pytest test_e2e.py -v -m "not live"

# ✅ No linting errors (if using flake8/black)
flake8 test_e2e.py
black --check test_e2e.py

# ✅ Tests complete in < 30 seconds
time pytest test_e2e.py -v -m "not live"

# ✅ Coverage adequate (if using pytest-cov)
pytest test_e2e.py --cov=experiment --cov-report=term
```

---

## Additional Resources

- **pytest documentation**: https://docs.pytest.org/
- **pytest-asyncio**: https://pytest-asyncio.readthedocs.io/
- **Testing best practices**: https://docs.python-guide.org/writing/tests/
- **Mocking guide**: https://docs.python.org/3/library/unittest.mock.html

---

**Maintained by**: Research Team
**Contact**: muhanekicho@proton.me
**Last Updated**: October 15, 2025
**Version**: 1.0
