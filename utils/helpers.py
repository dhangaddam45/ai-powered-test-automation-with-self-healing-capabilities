"""
Helper utilities for AI Test Automation
"""
import os
from typing import Dict, Any
import yaml
from pathlib import Path


def load_yaml_config(config_path: str) -> Dict[str, Any]:
    """Load YAML configuration file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_config_file(config_name: str) -> str:
    """Get full path to configuration file"""
    config_dir = Path(__file__).parent.parent / "config"
    config_file = config_dir / f"{config_name}.yaml"
    
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_file}")
    
    return str(config_file)


def get_environment_config(env_name: str = "dev") -> Dict[str, Any]:
    """Get environment-specific configuration"""
    config_file = get_config_file("environments")
    config = load_yaml_config(config_file)
    
    if env_name not in config:
        raise ValueError(f"Environment '{env_name}' not found in configuration")
    
    return config[env_name]


def get_settings() -> Dict[str, Any]:
    """Get application settings"""
    config_file = get_config_file("settings")
    return load_yaml_config(config_file)


def get_env_variable(key: str, default: str = None) -> str:
    """Get environment variable with fallback"""
    return os.environ.get(key, default)


class ConfigManager:
    """Manages application configuration"""
    
    def __init__(self, env: str = "dev"):
        self.env = env
        self.settings = get_settings()
        self.env_config = get_environment_config(env)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        # First check environment-specific config
        if key in self.env_config:
            return self.env_config[key]
        
        # Then check general settings
        if key in self.settings:
            return self.settings[key]
        
        return default
    
    def get_base_url(self) -> str:
        """Get base URL for current environment"""
        return self.env_config.get('base_url')
    
    def get_browser(self) -> str:
        """Get browser configuration"""
        return self.env_config.get('browser', 'chrome')
    
    def is_headless(self) -> bool:
        """Check if running in headless mode"""
        return self.env_config.get('headless', False)


def retry_on_exception(func, max_retries: int = 3, delay: float = 1):
    """Retry a function on exception"""
    import time
    
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(delay)


def measure_execution_time(func):
    """Decorator to measure function execution time"""
    import time
    from functools import wraps
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            execution_time = time.time() - start_time
            print(f"{func.__name__} executed in {execution_time:.2f} seconds")
    
    return wrapper
