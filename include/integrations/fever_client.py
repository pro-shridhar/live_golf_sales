# dags/helpers/fever_client.py
import os
import time
import logging
import requests
from typing import Tuple, List, Dict
from airflow.models import Variable
from include.utils.retry_utils import retry_with_backoff
from include.utils.token_manager import TokenManager

class FeverClient:
    def __init__(self):
        self.auth_url = "https://data-reporting-api.prod.feverup.com/v1/auth/token"
        self.api_url = "https://data-reporting-api.prod.feverup.com/v1"
        self.username = Variable.get("FEVER_USERNAME")
        self.password = Variable.get("FEVER_PASSWORD")

        # Initialize token manager
        self.token_manager = TokenManager(
            cache_key="FEVER_TOKEN_CACHE",
            cache_duration=28 * 60  # 29 minutes. Fever token expires in 30 minutes.
        )

        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _get_token(self, timeout=60, force_refresh=False) -> str:
        """
        Get authentication token
        
        Args:
            timeout: Request timeout in seconds (default: 60, increased automatically on retries)
            force_refresh: If True, force a new token fetch even if cached token exists
        
        Returns:
            Access token string
        """
        cached_token = self.token_manager.get_token(force_refresh=force_refresh)
        if cached_token:
            return cached_token
        
        # Fetch new token (timeout passed as keyword arg to avoid conflict with retry decorator)
        token = self._fetch_new_token(timeout=timeout)
        
        # Store new token
        self.token_manager.save_token(token)
        
        return token

    @retry_with_backoff(max_retries=3, initial_timeout=60, timeout_increment=30, 
                       backoff_base=2, backoff_multiplier=2, operation_name="Token fetch")
    def _fetch_new_token(self, timeout=60) -> str:
        """
        Fetch a new authentication token from the API.
        This method is wrapped with retry logic.
        
        Args:
            timeout: Request timeout in seconds (default: 60, increased automatically on retries)
        
        Returns:
            Access token string
        """
        payload = {
            "username": self.username,
            "password": self.password,
            "grant_type": "password",
            "scope": "",
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        r = self.session.post(self.auth_url, data=payload, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r.json().get("access_token")

    def _fetch_pages_by_search_id(self, search_id: str, token: str, poll_interval=5, timeout_seconds=300) -> List[Dict]:
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        start = time.time()
        included_fields = (
            "&included_fields=booking_questions"
            "&included_fields=gallery"
            "&included_fields=owner"
            "&included_fields=plan_codes"
            "&included_fields=purchase_location_sources"
            "&included_fields=session"
            "&included_fields=taxonomies"
            "&included_fields=utm"
            "&included_fields=buyer"
        )

        # Step 1: Poll until data is ready or timeout
        max_attempts = int(timeout_seconds / poll_interval)
        response_data = None

        for attempt in range(max_attempts):
            url = f"{self.api_url}/reports/order-sales/search/{search_id}?page=0{included_fields}"
            r = self.session.get(url, headers=headers, timeout=60)
            
            # Handle 401 during polling - refresh token and retry
            if r.status_code == 401:
                logging.warning("Token expired during polling (401). Refreshing token...")
                token = self._get_token(force_refresh=True)
                headers["Authorization"] = f"Bearer {token}"
                r = self.session.get(url, headers=headers, timeout=60)

            if r.status_code == 202:
                time.sleep(poll_interval)
                continue

            r.raise_for_status()
            response_data = r.json()
            break
        else:
            raise TimeoutError("Search polling timed out.")

        partition_info = response_data.get("partition_info", [])
        all_records = []

        for partition in partition_info:
            endpoint = partition.get("endpoint")
            if not endpoint:
                continue
            page_url = f"{self.api_url}/reports/order-sales/search{endpoint}{included_fields}"
            rr = self.session.get(page_url, headers=headers, timeout=60)
            
            # Handle 401 during partition fetching - refresh token and retry
            if rr.status_code == 401:
                logging.warning("Token expired during partition fetch (401). Refreshing token...")
                token = self._get_token(force_refresh=True)
                headers["Authorization"] = f"Bearer {token}"
                rr = self.session.get(page_url, headers=headers, timeout=60)
            
            rr.raise_for_status()
            all_records.extend(rr.json().get("data", []))

        return all_records
    
    def get_order_sales(self, date_from: str = "2025-11-01 00:00", date_to: str = "2025-11-30 23:59", date_field: str = "CREATED_DATE_UTC") -> Tuple[List[Dict], str]:
        try:
            token = self._get_token()
            url = f"{self.api_url}/reports/order-sales/search"
            payload = {
                "order_ids": [],
                "plan_ids": [],
                "date_field": date_field,
                "date_from": date_from,
                "date_to": date_to,
            }
            headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
            r = self.session.post(url, json=payload, headers=headers, timeout=60)
            
            # Handle 401 Unauthorized - refresh token and retry
            if r.status_code == 401:
                logging.warning("Token expired (401). Refreshing token...")
                token = self._get_token(force_refresh=True)
                headers["Authorization"] = f"Bearer {token}"
                r = self.session.post(url, json=payload, headers=headers, timeout=60)
            
            if r.status_code == 202:
                search_id = r.json().get("search_id")
                records = self._fetch_pages_by_search_id(search_id, token)
                return records, None
            else:
                err = r.json().get("detail", r.text)
                return [], f"API error: {err}"
        except Exception as e:
            return [], str(e)
        
        
    def get_plans(self, max_retries: int = 60, sleep_seconds: int = 5):
        """Fetch Plans data from Fever API with polling safeguards."""
        try:
            token = self._get_token()
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            }

            # Step 1: initiate plan search
            search_url = f"{self.api_url}/plans/search"
            r = self.session.post(search_url, json={"plan_ids": []}, headers=headers, timeout=60)
            
            # Handle 401 Unauthorized - refresh token and retry
            if r.status_code == 401:
                logging.warning("Token expired (401). Refreshing token...")
                token = self._get_token(force_refresh=True)
                headers["Authorization"] = f"Bearer {token}"
                r = self.session.post(search_url, json={"plan_ids": []}, headers=headers, timeout=60)
            
            r.raise_for_status()

            # Validate and extract search_id
            search_id = r.json().get("search_id")
            if not search_id:
                raise ValueError(f"Missing search_id in response: {r.text}")

            # Step 2: poll for completed result using search_id
            page_url = f"{self.api_url}/plans/search/{search_id}?page=0"

            for attempt in range(max_retries):
                rr = self.session.get(page_url, headers=headers, timeout=60)
                
                # Handle 401 during polling - refresh token and retry
                if rr.status_code == 401:
                    logging.warning("Token expired during polling (401). Refreshing token...")
                    token = self._get_token(force_refresh=True)
                    headers["Authorization"] = f"Bearer {token}"
                    rr = self.session.get(page_url, headers=headers, timeout=60)
                
                if rr.status_code == 202:
                    time.sleep(sleep_seconds)
                    continue

                rr.raise_for_status()
                data = rr.json().get("data", [])
                break
            else:
                raise TimeoutError(
                    f"Plan polling exceeded {max_retries * sleep_seconds} seconds without completion."
                )

            return data, None

        except Exception as e:
            return [], str(e)
        
    def get_sessions(self):
        """Fetch all session data from Fever API (with pagination)."""
        try:
            token = self._get_token()
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            }

            # Step 1: Initiate session search
            search_url = f"{self.api_url}/sessions/search"
            r = self.session.post(search_url, json={"session_ids": []}, headers=headers, timeout=60)
            
            # Handle 401 Unauthorized - refresh token and retry
            if r.status_code == 401:
                logging.warning("Token expired (401). Refreshing token...")
                token = self._get_token(force_refresh=True)
                headers["Authorization"] = f"Bearer {token}"
                r = self.session.post(search_url, json={"session_ids": []}, headers=headers, timeout=60)

            if r.status_code != 202:
                raise ValueError(f"Unexpected response: {r.status_code}, {r.text}")

            search_id = r.json().get("search_id")
            if not search_id:
                raise ValueError(f"No search_id found in response: {r.text}")

            # Step 2: Poll until data is ready (bounded by time)
            max_wait = 300  # seconds
            poll_interval = 5
            start = time.time()
            response = None

            while time.time() - start <= max_wait:
                page_url = f"{self.api_url}/sessions/search/{search_id}?page=0"
                rr = self.session.get(page_url, headers=headers, timeout=60)
                
                # Handle 401 during polling - refresh token and retry
                if rr.status_code == 401:
                    logging.warning("Token expired during polling (401). Refreshing token...")
                    token = self._get_token(force_refresh=True)
                    headers["Authorization"] = f"Bearer {token}"
                    rr = self.session.get(page_url, headers=headers, timeout=60)

                if rr.status_code == 202:
                    time.sleep(poll_interval)
                    continue

                rr.raise_for_status()
                response = rr.json()
                break

            if not response:
                raise TimeoutError("Session polling timed out.")

            # Step 3: Fetch all pages safely (bounded by max_pages)
            all_data = []
            max_pages = 500  # safety cap
            page = 0

            while page < max_pages:
                page_url = f"{self.api_url}/sessions/search/{search_id}?page={page}"
                rr = self.session.get(page_url, headers=headers, timeout=60)
                
                # Handle 401 during pagination - refresh token and retry
                if rr.status_code == 401:
                    logging.warning("Token expired during pagination (401). Refreshing token...")
                    token = self._get_token(force_refresh=True)
                    headers["Authorization"] = f"Bearer {token}"
                    rr = self.session.get(page_url, headers=headers, timeout=60)

                # Gracefully handle 400 (invalid page)
                if rr.status_code == 400:
                    # Stop pagination — no more pages
                    break

                rr.raise_for_status()
                response = rr.json()
                data = response.get("data", [])
                if not data:
                    break

                all_data.extend(data)

                meta = response.get("meta", {})
                current_page = meta.get("current_page", page)
                total_pages = meta.get("total_pages")

                if total_pages is not None and current_page + 1 >= total_pages:
                    break

                page += 1
                time.sleep(0.5)

            if page >= max_pages:
                raise ValueError(f"Pagination exceeded safe limit ({max_pages}).")

            return all_data, None

        except Exception as e:
            return [], str(e)

    def get_partition_info(self, date_from: str, date_to: str, date_field: str = "CREATED_DATE_UTC") -> Tuple[List[Dict], str]:
        """
        Get partition metadata for order sales search.
        This initiates the search and polls until partition info is ready.

        Args:
            date_from: Start date (e.g., "2025-01-17 00:00")
            date_to: End date (e.g., "2025-01-17 23:59")
            date_field: CREATED_DATE_UTC or UPDATED_DATE_UTC

        Returns:
            Tuple of (partition_list, error_message)
            partition_list contains: [{"endpoint": "/12345?partition=0"}, ...]
        """
        try:
            token = self._get_token()
            url = f"{self.api_url}/reports/order-sales/search"
            payload = {
                "order_ids": [],
                "plan_ids": [],
                "date_field": date_field,
                "date_from": date_from,
                "date_to": date_to,
            }
            headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}

            # Initiate search
            r = self.session.post(url, json=payload, headers=headers, timeout=60)
            
            # Handle 401 Unauthorized - refresh token and retry
            if r.status_code == 401:
                logging.warning("Token expired (401). Refreshing token...")
                token = self._get_token(force_refresh=True)
                headers["Authorization"] = f"Bearer {token}"
                r = self.session.post(url, json=payload, headers=headers, timeout=60)
            
            if r.status_code != 202:
                err = r.json().get("detail", r.text)
                return [], f"API error: {err}"

            search_id = r.json().get("search_id")
            if not search_id:
                return [], "No search_id returned from API"

            # Poll until partition info is ready
            headers_get = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
            included_fields = (
                "&included_fields=booking_questions"
                "&included_fields=gallery"
                "&included_fields=owner"
                "&included_fields=plan_codes"
                "&included_fields=purchase_location_sources"
                "&included_fields=session"
                "&included_fields=taxonomies"
                "&included_fields=utm"
                "&included_fields=buyer"
            )

            poll_interval = 5
            timeout_seconds = 300
            start = time.time()

            while True:
                url_poll = f"{self.api_url}/reports/order-sales/search/{search_id}?page=0{included_fields}"
                rr = self.session.get(url_poll, headers=headers_get, timeout=60)
                
                # Handle 401 during polling - refresh token and retry
                if rr.status_code == 401:
                    logging.warning("Token expired during polling (401). Refreshing token...")
                    token = self._get_token(force_refresh=True)
                    headers_get["Authorization"] = f"Bearer {token}"
                    rr = self.session.get(url_poll, headers=headers_get, timeout=60)

                if rr.status_code == 202:
                    if time.time() - start > timeout_seconds:
                        raise TimeoutError("Partition metadata polling timed out.")
                    time.sleep(poll_interval)
                    continue

                rr.raise_for_status()
                response_data = rr.json()
                break

            # Extract partition info
            partition_info = response_data.get("partition_info", [])
            return partition_info, None

        except Exception as e:
            return [], str(e)

    @retry_with_backoff(max_retries=3, initial_timeout=120, timeout_increment=60, 
                       backoff_base=5, backoff_multiplier=2, operation_name="Partition fetch")
    def fetch_sales_search_partition(self, endpoint: str, token: str = None, timeout: int = 120) -> Tuple[List[Dict], str, str]:
        """
        Fetch data from a specific partition endpoint with retry logic for timeouts.

        Args:
            endpoint: Partition endpoint path (e.g., "/12345?partition=0")
            token: Optional authentication token. If not provided, will fetch a new one.
            timeout: Request timeout in seconds (default: 120, increased automatically on retries by decorator)

        Returns:
            Tuple of (records_list, error_message, updated_token)
            - If successful: (data, None, token)
            - If error: ([], error_message, token)
            - Token is updated if refreshed during 401 handling
        """
        # Reuse provided token or fetch a new one
        if token is None:
            token = self._get_token()
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

        included_fields = (
            "&included_fields=booking_questions"
            "&included_fields=gallery"
            "&included_fields=owner"
            "&included_fields=plan_codes"
            "&included_fields=purchase_location_sources"
            "&included_fields=session"
            "&included_fields=taxonomies"
            "&included_fields=utm"
            "&included_fields=buyer"
        )

        # Construct full URL
        url = f"{self.api_url}/reports/order-sales/search{endpoint}{included_fields}"

        try:
            # Use tuple timeout: (connect_timeout, read_timeout)
            timeout_tuple = (30, timeout)
            r = self.session.get(url, headers=headers, timeout=timeout_tuple)
            
            # Check for 401 Unauthorized - retry after refreshing token
            if r.status_code == 401:
                logging.warning(f"Token expired (401). Refreshing token...")
                token = self._get_token(force_refresh=True)  # Force refresh on 401
                headers["Authorization"] = f"Bearer {token}"
                # Retry the request with new token
                r = self.session.get(url, headers=headers, timeout=timeout_tuple)
            
            r.raise_for_status()
            data = r.json().get("data", [])
            return data, None, token

        except (requests.exceptions.Timeout, requests.exceptions.ReadTimeout):
            # Let timeout exceptions propagate to decorator for retry
            raise
        except Exception as e:
            # For other unexpected errors, return tuple instead of raising
            return [], str(e), token
