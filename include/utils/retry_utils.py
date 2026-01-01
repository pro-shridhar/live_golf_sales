"""
Retry utilities for handling API calls with exponential backoff.
"""
import time
import logging
import requests
from typing import Callable
from functools import wraps


def retry_with_backoff(max_retries=3, initial_timeout=60, timeout_increment=30, 
                      backoff_base=2, backoff_multiplier=2, operation_name="operation"):
    """
    Decorator for retrying functions with exponential backoff on timeout errors.
    
    Args:
        max_retries: Maximum number of retry attempts
        initial_timeout: Initial timeout in seconds
        timeout_increment: How much to increase timeout per retry
        backoff_base: Base wait time for backoff (seconds)
        backoff_multiplier: Multiplier for exponential backoff
        operation_name: Name of operation for logging
    
    Usage:
        @retry_with_backoff(max_retries=3, initial_timeout=60, operation_name="Token fetch")
        def _get_token(self, timeout=60):
            # function implementation
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    # Calculate timeout for this attempt
                    attempt_timeout = initial_timeout + (attempt * timeout_increment)
                    # Always update timeout in kwargs (function will use this if it accepts timeout parameter)
                    kwargs['timeout'] = attempt_timeout
                    return func(*args, **kwargs)
                except (requests.exceptions.Timeout, requests.exceptions.ReadTimeout) as e:
                    if attempt < max_retries - 1:
                        wait_time = backoff_base * (backoff_multiplier ** attempt)
                        logging.warning(
                            f"⏱️ {operation_name} timeout (attempt {attempt + 1}/{max_retries}): {str(e)}. "
                            f"Retrying in {wait_time}s with timeout={attempt_timeout}s..."
                        )
                        time.sleep(wait_time)
                    else:
                        raise Exception(f"{operation_name} failed after {max_retries} attempts: {str(e)}")
                except requests.exceptions.RequestException as e:
                    # For non-timeout request errors, raise immediately
                    raise Exception(f"{operation_name} error: {str(e)}")
            raise Exception(f"{operation_name} failed after {max_retries} attempts")
        return wrapper
    return decorator

