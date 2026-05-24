"""
Reliability utilities: retry logic, input validation, error handling.

Provides production-ready primitives for resilient operations.
"""

import json
import time
import logging
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar
from functools import wraps

logger = logging.getLogger(__name__)

T = TypeVar('T')


class RetryConfig:
    """Configuration for retry logic."""
    def __init__(
        self,
        max_attempts: int = 3,
        initial_backoff: float = 1.0,
        max_backoff: float = 30.0,
        backoff_multiplier: float = 2.0,
        jitter: bool = True,
    ):
        self.max_attempts = max_attempts
        self.initial_backoff = initial_backoff
        self.max_backoff = max_backoff
        self.backoff_multiplier = backoff_multiplier
        self.jitter = jitter


def retry(
    config: RetryConfig = None,
    on_exceptions: tuple = (Exception,),
    on_success: Optional[Callable] = None,
):
    """Decorator for retrying failed operations with exponential backoff."""
    if config is None:
        config = RetryConfig()

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            backoff = config.initial_backoff

            for attempt in range(1, config.max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    if on_success:
                        on_success(result, attempt)
                    logger.debug(f"{func.__name__} succeeded on attempt {attempt}")
                    return result
                except on_exceptions as e:
                    last_exception = e
                    if attempt < config.max_attempts:
                        jitter = (
                            (time.time() % 1.0) * 0.1 if config.jitter else 0
                        )
                        wait_time = min(backoff + jitter, config.max_backoff)
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt}/{config.max_attempts}): {e}. "
                            f"Retrying in {wait_time:.1f}s..."
                        )
                        time.sleep(wait_time)
                        backoff *= config.backoff_multiplier
                    else:
                        logger.error(
                            f"{func.__name__} failed after {config.max_attempts} attempts: {e}"
                        )

            raise last_exception or Exception(f"{func.__name__} failed")
        return wrapper
    return decorator


def load_json_with_retry(
    file_path: Path,
    max_retries: int = 3,
    default: Any = None,
) -> Any:
    """Load JSON file with retry logic and fallback to default."""
    config = RetryConfig(max_attempts=max_retries)

    @retry(config=config, on_exceptions=(OSError, IOError, json.JSONDecodeError))
    def _load():
        with open(file_path, "r") as f:
            return json.load(f)

    try:
        return _load()
    except Exception as e:
        logger.warning(f"Failed to load {file_path}: {e}. Using default.")
        return default if default is not None else {}


def save_json_atomically(
    file_path: Path,
    data: dict,
    max_retries: int = 3,
) -> bool:
    """Save JSON atomically (write to temp, then rename)."""
    temp_path = file_path.with_suffix(".tmp")
    config = RetryConfig(max_attempts=max_retries)

    @retry(config=config, on_exceptions=(OSError, IOError))
    def _save():
        with open(temp_path, "w") as f:
            json.dump(data, f, indent=2)
        temp_path.replace(file_path)  # Atomic on POSIX

    try:
        _save()
        logger.debug(f"State saved atomically: {file_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to save state: {e}")
        if temp_path.exists():
            temp_path.unlink()
        return False


# Input Validation

def validate_pizza_name(name: str) -> tuple[bool, Optional[str]]:
    """Validate pizza name format."""
    if not name:
        return False, "Pizza name cannot be empty"
    if len(name) > 50:
        return False, "Pizza name too long (max 50 characters)"
    if not name.replace("-", "").replace("_", "").isalnum():
        return False, "Pizza name must be alphanumeric (- and _ allowed)"
    if name in ["new", "start", "watch", "dashboard", "bake", "recall", "status"]:
        return False, f"'{name}' is a reserved command name"
    return True, None


def validate_numeric_input(
    value: str,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None,
) -> tuple[bool, Optional[str]]:
    """Validate numeric input."""
    try:
        num = int(value)
        if min_value is not None and num < min_value:
            return False, f"Value must be >= {min_value}"
        if max_value is not None and num > max_value:
            return False, f"Value must be <= {max_value}"
        return True, None
    except ValueError:
        return False, f"'{value}' is not a valid number"


def validate_float_input(
    value: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
) -> tuple[bool, Optional[str]]:
    """Validate float input."""
    try:
        num = float(value)
        if min_value is not None and num < min_value:
            return False, f"Value must be >= {min_value}"
        if max_value is not None and num > max_value:
            return False, f"Value must be <= {max_value}"
        return True, None
    except ValueError:
        return False, f"'{value}' is not a valid number"


# Rate Limiting

class RateLimiter:
    """Simple rate limiter using sliding window."""
    def __init__(self, max_per_minute: int = 10):
        self.max = max_per_minute
        self.timestamps = []

    def allow(self) -> bool:
        """Check if action is allowed under rate limit."""
        now = time.time()
        # Remove timestamps older than 60 seconds
        self.timestamps = [t for t in self.timestamps if now - t < 60]

        if len(self.timestamps) < self.max:
            self.timestamps.append(now)
            return True
        return False

    def remaining(self) -> int:
        """Get remaining allowances before rate limit."""
        now = time.time()
        self.timestamps = [t for t in self.timestamps if now - t < 60]
        return max(0, self.max - len(self.timestamps))


# Health/Status tracking

class OperationStatus:
    """Track operation status for visibility."""
    def __init__(self, name: str):
        self.name = name
        self.start_time = time.time()
        self.end_time = None
        self.success = False
        self.error = None
        self.status = "running"

    def succeed(self):
        self.end_time = time.time()
        self.success = True
        self.status = "done"

    def fail(self, error: Exception):
        self.end_time = time.time()
        self.success = False
        self.error = str(error)
        self.status = "failed"

    def elapsed_seconds(self) -> float:
        end = self.end_time or time.time()
        return end - self.start_time

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "status": self.status,
            "elapsed_seconds": self.elapsed_seconds(),
            "error": self.error,
        }
