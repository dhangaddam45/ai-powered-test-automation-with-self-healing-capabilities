"""
Test configuration and fixtures
"""
import pytest
import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def mock_driver():
    """Fixture for mock WebDriver"""
    from unittest.mock import MagicMock
    driver = MagicMock()
    driver.get = MagicMock()
    driver.find_element = MagicMock()
    driver.save_screenshot = MagicMock()
    return driver


@pytest.fixture
def temp_config():
    """Fixture for temporary configuration"""
    import tempfile
    with tempfile.TemporaryDirectory() as temp_dir:
        yield temp_dir
