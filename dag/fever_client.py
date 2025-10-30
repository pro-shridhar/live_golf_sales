# dags/helpers/fever_client.py
import os
import time
import requests
from typing import Tuple, List, Dict

class FeverClient:
    def __init__(self):
        self.auth_url = "https://data-reporting-api.prod.feverup.com/v1/auth/token"
        self.api_url = "https://data-reporting-api.prod.feverup.com/v1"
        self.username = "username"
        self.password = "password"

        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _get_token(self, timeout=30) -> str:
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

        while True:
            url = f"{self.api_url}/reports/order-sales/search/{search_id}?page=0{included_fields}"
            r = self.session.get(url, headers=headers, timeout=60)
            if r.status_code == 202:
                if time.time() - start > timeout_seconds:
                    raise TimeoutError("Search polling timed out.")
                time.sleep(poll_interval)
                continue
            r.raise_for_status()
            response_data = r.json()
            break

        partition_info = response_data.get("partition_info", [])
        all_records = []

        for partition in partition_info:
            endpoint = partition.get("endpoint")
            if not endpoint:
                continue
            page_url = f"{self.api_url}/reports/order-sales/search{endpoint}{included_fields}"
            rr = self.session.get(page_url, headers=headers, timeout=60)
            rr.raise_for_status()
            all_records.extend(rr.json().get("data", []))

        return all_records

    def get_order_sales(self, date_from: str, date_to: str, date_field: str = "CREATED_DATE_UTC") -> Tuple[List[Dict], str]:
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
            r.raise_for_status()

            # Validate and extract search_id
            search_id = r.json().get("search_id")
            if not search_id:
                raise ValueError(f"Missing search_id in response: {r.text}")

            # Step 2: poll for completed result using search_id
            page_url = f"{self.api_url}/plans/search/{search_id}?page=0"

            for attempt in range(max_retries):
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

            if r.status_code == 202:
                search_id = r.json().get("search_id")
                if not search_id:
                    raise ValueError(f"No search_id found in response: {r.text}")
            else:
                raise ValueError(f"Unexpected response: {r.status_code}, {r.text}")

            # Step 2: Poll until data is ready
            # start = time.time()
            # while True:
            #     page_url = f"{self.api_url}/sessions/search/{search_id}?page=0"
            #     rr = self.session.get(page_url, headers=headers, timeout=60)

            #     if rr.status_code == 202:
            #         if time.time() - start > 300:
            #             raise TimeoutError("Session polling timed out.")
            #         time.sleep(5)
            #         continue

            #     rr.raise_for_status()
            #     response = rr.json()
            #     break  # data ready
            max_wait = 300  # 5 minutes
            poll_interval = 5
            start = time.time()

            while time.time() - start <= max_wait:
                page_url = f"{self.api_url}/sessions/search/{search_id}?page=0"
                rr = self.session.get(page_url, headers=headers, timeout=60)

                if rr.status_code == 202:
                    time.sleep(poll_interval)
                    continue

                rr.raise_for_status()
                response = rr.json()
                break
            else:
                raise TimeoutError("Session polling timed out.")


            # Step 3: Fetch all pages safely
            # all_data = []
            # page = 0
            # while True:
            #     page_url = f"{self.api_url}/sessions/search/{search_id}?page={page}"
            #     rr = self.session.get(page_url, headers=headers, timeout=60)

            #     rr.raise_for_status()
            #     response = rr.json()
            #     data = response.get("data", [])
            #     if not data:
            #         break

            #     all_data.extend(data)

            #     meta = response.get("meta", {})
            #     current_page = meta.get("current_page", page)
            #     total_pages = meta.get("total_pages")

            #     # stop if last page reached
            #     if total_pages is not None and current_page + 1 >= total_pages:
            #         break

            #     page += 1
            #     time.sleep(0.5)

            all_data = []
            page = 0
            max_pages = 500  # defensive cap

            while page < max_pages:
                page_url = f"{self.api_url}/sessions/search/{search_id}?page={page}"
                rr = self.session.get(page_url, headers=headers, timeout=60)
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
            else:
                raise ValueError(f"Reached max page limit ({max_pages}) — pagination may be broken.")


            return all_data, None

        except Exception as e:
            return [], str(e)
