"""
Generic token manager for API authentication tokens.
Provides reusable token storage and retrieval with pluggable storage backends.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import time
import json
import logging
from airflow.models import Variable


class TokenStorage(ABC):
    """Abstract base class for token storage backends."""
    
    @abstractmethod
    def get_token(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve token data from storage. Returns None if not found."""
        pass
    
    @abstractmethod
    def save_token(self, cache_key: str, token_data: Dict[str, Any]) -> bool:
        """Save token data to storage. Returns True if successful."""
        pass
    
    @abstractmethod
    def delete_token(self, cache_key: str) -> bool:
        """Delete token from storage. Returns True if successful."""
        pass


class AirflowVariableStorage(TokenStorage):
    """Token storage using Airflow Variables."""
    
    def get_token(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve token data from Airflow Variables."""
        try:
            cache_json = Variable.get(cache_key, default_var=None)
            if not cache_json:
                return None
            return json.loads(cache_json)
        except (TypeError, json.JSONDecodeError, KeyError):
            return None
        except Exception as e:
            logging.debug(f"Error reading token from Airflow Variables: {e}")
            return None
    
    def save_token(self, cache_key: str, token_data: Dict[str, Any]) -> bool:
        """Save token data to Airflow Variables."""
        try:
            Variable.set(cache_key, json.dumps(token_data))
            return True
        except Exception as e:
            logging.warning(f"Could not save token to Airflow Variables: {e}")
            return False
    
    def delete_token(self, cache_key: str) -> bool:
        """Delete token from Airflow Variables."""
        try:
            Variable.delete(cache_key)
            return True
        except Exception as e:
            logging.warning(f"Could not delete token from Airflow Variables: {e}")
            return False


class TokenManager:
    """
    Generic token manager for API authentication tokens.
    Handles caching, expiration, and storage abstraction.
    
    Usage:
        manager = TokenManager(cache_key="MY_API_TOKEN_CACHE")
        token = manager.get_token()
        if not token:
            token = fetch_new_token_from_api()
            manager.save_token(token)
    """
    
    def __init__(
        self,
        cache_key: str,
        storage: TokenStorage = None,
        cache_duration: int = 50 * 60,  # 50 minutes default
        token_field: str = "token",
        expires_at_field: str = "expires_at"
    ):
        """
        Initialize TokenManager.
        
        Args:
            cache_key: Unique key for storing token (e.g., "FEVER_TOKEN_CACHE")
            storage: TokenStorage implementation (defaults to AirflowVariableStorage)
            cache_duration: Token cache duration in seconds (default: 50 minutes)
            token_field: Field name for token in stored data (default: "token")
            expires_at_field: Field name for expiration timestamp (default: "expires_at")
        """
        self.cache_key = cache_key
        self.storage = storage or AirflowVariableStorage()
        self.cache_duration = cache_duration
        self.token_field = token_field
        self.expires_at_field = expires_at_field
    
    def get_token(self, force_refresh: bool = False) -> Optional[str]:
        """
        Get cached token if valid, otherwise return None.
        Uses early exit pattern for readability.
        
        Args:
            force_refresh: If True, skip cache and return None
        
        Returns:
            Token string if valid cached token exists, None otherwise
        """
        # Early exit: Skip cache if force refresh requested
        if force_refresh:
            return None
        
        # Early exit: No cached data found
        cached_data = self.storage.get_token(self.cache_key)
        if not cached_data:
            return None
        
        # Extract token and expiration
        token = cached_data.get(self.token_field)
        expires_at = cached_data.get(self.expires_at_field, 0)
        current_time = time.time()
        
        # Early exit: Token expired or invalid
        if not token or current_time >= expires_at:
            logging.debug("Cached token expired or invalid")
            return None
        
        logging.info(f"Reusing cached token (expires in {int(expires_at - current_time)}s)")
        return token
    
    def save_token(self, token: str) -> bool:
        """
        Save token with expiration timestamp.
        
        Args:
            token: Token string to save
        
        Returns:
            True if saved successfully, False otherwise
        """
        current_time = time.time()
        expires_at = current_time + self.cache_duration
        
        token_data = {
            self.token_field: token,
            self.expires_at_field: expires_at
        }
        
        success = self.storage.save_token(self.cache_key, token_data)
        if success:
            logging.info(f"Token saved (valid for {self.cache_duration // 60} minutes)")
        return success
    
    def delete_token(self) -> bool:
        """
        Delete cached token.
        
        Returns:
            True if deleted successfully, False otherwise
        """
        return self.storage.delete_token(self.cache_key)

