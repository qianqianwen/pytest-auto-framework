"""Root conftest -- shared fixtures available to every test module.

Key fixtures
------------
* ``config``     -- environment-aware configuration object
* ``api_client`` -- pre-configured HTTP client (session-scoped)
* ``api``        -- per-test alias with automatic cleanup
"""

import urllib3
import pytest

from config.config import Config
from core.api_client import APIClient
from core.logger import get_logger

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def pytest_addoption(parser):
    """Register custom CLI options."""
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        choices=["dev", "staging", "prod"],
        help="Target environment (default: dev)",
    )


@pytest.fixture(scope="session")
def config(request) -> Config:
    """Session-scoped configuration loaded from the chosen environment."""
    env = request.config.getoption("--env")
    cfg = Config(env=env)
    logger = get_logger("conftest", level=cfg.log_level)
    logger.info("Loaded config: %s (base_url=%s)", cfg, cfg.base_url)
    return cfg


@pytest.fixture(scope="session")
def api_client(config) -> APIClient:
    """Session-scoped API client.  Closed automatically after all tests."""
    client = APIClient(
        base_url=config.base_url,
        timeout=config.timeout,
        retry_count=config.retry_count,
        verify_ssl=config.verify_ssl,
    )
    yield client
    client.close()


@pytest.fixture
def api(api_client) -> APIClient:
    """Function-scoped alias so tests read naturally: ``api.get(...)``."""
    return api_client
