# Pytest API Test Automation Framework

A lightweight, extensible API test automation framework built with **Python** and **pytest**. It demonstrates industry best practices for automated testing, including multi-environment configuration, data-driven testing, custom assertions, retry logic, and CI/CD integration.

The framework tests the [JSONPlaceholder](https://jsonplaceholder.typicode.com) REST API as a sample target.

## Project Structure

```
pytest-auto-framework/
├── config/                     # Configuration management
│   ├── config.py               # Config loader (singleton)
│   └── environments/           # Per-environment YAML files
│       ├── dev.yaml
│       ├── staging.yaml
│       └── prod.yaml
├── core/                       # Core framework modules
│   ├── api_client.py           # HTTP client with retry & logging
│   ├── assertions.py           # Custom assertion helpers
│   └── logger.py               # Centralized logging (console + file)
├── tests/                      # Test cases
│   ├── test_users.py           # CRUD tests for /users
│   ├── test_posts.py           # Tests for /posts & /comments
│   └── test_data_driven.py     # Data-driven parameterized tests
├── data/                       # External test data (JSON)
│   ├── test_users.json
│   └── test_posts.json
├── utils/                      # Utility modules
│   └── data_loader.py          # JSON/YAML test data loader
├── reports/                    # Test reports & logs (git-ignored)
├── conftest.py                 # Root fixtures (config, api_client)
├── pytest.ini                  # Pytest configuration & markers
├── requirements.txt            # Python dependencies
├── .github/workflows/ci.yml    # GitHub Actions CI pipeline
└── .gitignore
```

## Key Features

| Feature | Description |
|---|---|
| **Multi-Environment Config** | Switch between `dev` / `staging` / `prod` via `--env` CLI flag or `TEST_ENV` env var |
| **API Client with Retry** | Automatic retry on transient failures with linear back-off |
| **Custom Assertions** | `assert_status`, `assert_json_key`, `assert_json_schema`, `assert_response_time` |
| **Data-Driven Testing** | Test cases loaded from external JSON files, fully separated from test logic |
| **Parameterized Tests** | `pytest.mark.parametrize` for boundary and multi-input testing |
| **Centralized Logging** | Rotating file handler + console output with configurable log level |
| **CI/CD Ready** | GitHub Actions pipeline testing on Python 3.10 / 3.11 / 3.12 |
| **HTML Reports** | `pytest-html` integration for rich test reports |
| **Parallel Execution** | `pytest-xdist` support for running tests in parallel |

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/qianqianwen/pytest-auto-framework.git
cd pytest-auto-framework
pip install -r requirements.txt
```

### Run Tests

```bash
# Run all tests (default: dev environment)
pytest

# Run against a specific environment
pytest --env staging

# Run with HTML report
pytest --html=reports/report.html --self-contained-html

# Run only smoke tests
pytest -m smoke

# Run tests in parallel (4 workers)
pytest -n 4

# Run a specific test file
pytest tests/test_users.py

# Run with verbose output
pytest -v -s
```

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `TEST_ENV` | Target environment (`dev`, `staging`, `prod`) | `dev` |

## Design Decisions

### Why a custom `APIClient` instead of raw `requests`?

The `APIClient` class adds retry logic, structured logging, and a `Response` wrapper that simplifies assertions. This abstraction keeps test code clean and focused on business logic rather than HTTP plumbing.

### Why external JSON data files?

Separating test data from test logic makes it easy for non-developers (e.g. QA analysts) to add test cases without modifying Python code. It also makes test maintenance easier when the API contract changes.

### Why custom assertion helpers?

Custom assertions produce descriptive error messages that include the actual response body, making test failures easier to diagnose without re-running tests with extra logging.

## Framework Architecture

```
┌─────────────────────────────────────────────────┐
│                  Test Layer                      │
│  test_users.py  test_posts.py  test_data_driven │
└──────────────────────┬──────────────────────────┘
                       │ uses fixtures
┌──────────────────────┴──────────────────────────┐
│               conftest.py (Fixtures)             │
│         config / api_client / api                │
└──────────────────────┬──────────────────────────┘
                       │ depends on
┌──────────────────────┴──────────────────────────┐
│                 Core Layer                       │
│  APIClient    Assertions    Logger               │
└──────────────────────┬──────────────────────────┘
                       │ reads
┌──────────────────────┴──────────────────────────┐
│              Config / Data Layer                 │
│  config/environments/*.yaml    data/*.json       │
└─────────────────────────────────────────────────┘
```

## Adding New Tests

1. **Create a test file** in `tests/` (must start with `test_`).
2. **Use the `api` fixture** to make HTTP calls.
3. **Use assertion helpers** from `core.assertions` for validation.
4. For data-driven tests, add a JSON file to `data/` and load it with `utils.data_loader`.

Example:

```python
from core.assertions import assert_status, assert_json_key

def test_get_album(api):
    resp = api.get("/albums/1")
    assert_status(resp, 200)
    assert_json_key(resp, "userId", 1)
```

## CI/CD

The GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push and pull request to `main`:

- Tests against Python 3.10, 3.11, and 3.12
- Generates and uploads HTML test reports as artifacts

## License

MIT
