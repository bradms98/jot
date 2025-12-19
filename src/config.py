"""Configuration management for jot."""

from dataclasses import dataclass
from pathlib import Path

CONFIG_PATH = Path.home() / 'jot' / 'config.toml'


@dataclass
class Config:
    """Configuration settings for jot."""
    list_limit: int = 10
    vault_path: Path = Path.home() / 'jot'


def load_config() -> Config:
    """Load config from file, return defaults if not found."""
    config = Config()

    if not CONFIG_PATH.exists():
        return config

    # Try to parse TOML (Python 3.11+ has tomllib built-in)
    try:
        try:
            import tomllib
        except ImportError:
            # Fallback for Python < 3.11
            try:
                import tomli as tomllib
            except ImportError:
                # No TOML parser available, use defaults
                return config

        with open(CONFIG_PATH, 'rb') as f:
            data = tomllib.load(f)

        if 'list_limit' in data:
            config.list_limit = int(data['list_limit'])
        if 'vault_path' in data:
            config.vault_path = Path(data['vault_path']).expanduser()
    except Exception:
        # Use defaults on any error
        pass

    return config
