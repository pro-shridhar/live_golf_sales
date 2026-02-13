from datetime import datetime, timedelta, timezone
import os
import logging
import pandas as pd
from typing import Iterator
from include.config.table_configs import tables_config
from include.utils.retry_utils import retry_with_backoff 
from include.utils.gcs_utils import upload_geonames_file, archive_geonames_file, get_gcs_client
import io

BASE_URL = "https://download.geonames.org/export/dump/"
CHUNK_SIZE = 50_000

class GeonamesClient:
    """
    Client responsible for interacting with Geonames dump files and GCS storage.
    """

    def __init__(self, 
                 temp_dir: str = "/tmp/geonames_updates", 
                 gcs_bucket_name: str = None):
        self.base_url = BASE_URL
        self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)

        if gcs_bucket_name is None:
            raise ValueError("gcs_bucket_name must be provided")
        self.gcs_bucket_name = gcs_bucket_name
        self.gcs_client = get_gcs_client()
        self.bucket = self.gcs_client.bucket(gcs_bucket_name)

    @retry_with_backoff(
        max_retries=3,
        initial_timeout=60,
        timeout_increment=30,
        operation_name="Geonames file download"
    )
    def _download_file(self, filename: str, timeout=60) -> str | None:
        """
        Download from GeoNames source (used for initial download/upload).
        """
        url = f"{self.base_url}{filename}"
        file_path = os.path.join(self.temp_dir, filename)

        logging.info(f"Downloading Geonames file: {url}")
        import requests
        response = requests.get(url, timeout=timeout)

        if response.status_code == 404:
            logging.info(f"File not found on Geonames: {filename}")
            return None

        response.raise_for_status()

        with open(file_path, "wb") as f:
            f.write(response.content)

        return file_path

    def download_and_upload(self, filename: str, gcs_folder: str) -> str | None:
        """
        Download a Geonames file and upload it to the GCS inbox bucket.
        """
        local_path = self._download_file(filename)
        if not local_path:
            return None

        gcs_path = f"{gcs_folder}/{filename}"

        upload_geonames_file(
            source_file_path=local_path,
            destination_path=gcs_path,
        )

        return gcs_path

    # def get_modifications(self, date_str: str) -> Iterator[pd.DataFrame]:
    #     """
    #     Yield chunked DataFrames by reading the modifications file directly from GCS.
    #     """
    #     gcs_file_path = f"geonames/updates/modifications-{date_str}.txt"
    #     blob = self.bucket.blob(f"data/{gcs_file_path}")  

    #     if not blob.exists():
    #         logging.info(f"Modifications file not found in GCS: {gcs_file_path}")
    #         return iter([])

    #     # content = blob.download_as_bytes()
    #     # buffer = io.BytesIO(content)

    #     # return pd.read_csv(
    #     #     buffer,
    #     #     sep="\t",
    #     #     names=tables_config["geonames"]["cols"],
    #     #     header=None,
    #     #     dtype=str,
    #     #     chunksize=CHUNK_SIZE,
    #     #     encoding="utf-8",
    #     #     on_bad_lines="skip",
    #     # )

    #     with blob.open("rb") as f:
    #         yield from pd.read_csv(
    #             f,
    #             sep="\t",
    #             names=tables_config["geonames"]["cols"],
    #             header=None,
    #             dtype=str,
    #             chunksize=CHUNK_SIZE,
    #             encoding="utf-8",
    #             on_bad_lines="skip",)

    def get_modifications(self, date_str: str) -> Iterator[pd.DataFrame]:
        """
        Yield chunked DataFrames by reading ALL unarchived modification files
        up to a given date from the inbox bucket.
        """
        prefix = "data/geonames/updates/"
        blobs = self.bucket.list_blobs(prefix=prefix)

        for blob in blobs:
            file_name = blob.name.split("/")[-1]

            if not file_name.startswith("modifications-"):
                continue

            file_date = file_name.replace("modifications-", "").replace(".txt", "")

            # only process files up to requested date
            if file_date <= date_str:
                logging.info(f"Reading modifications file: {file_name}")

                yield from pd.read_csv(
                    blob.open("rb"),
                    sep="\t",
                    names=tables_config["geonames"]["cols"],
                    header=None,
                    dtype=str,
                    chunksize=CHUNK_SIZE,
                    encoding="utf-8",
                    on_bad_lines="skip",
                )


    # def get_deletes(self, date_str: str) -> pd.DataFrame | None:
        # """
        # Read deleted geonames file directly from GCS into DataFrame.
        # """
        # gcs_file_path = f"geonames/deletes/deletes-{date_str}.txt"
        # blob = self.bucket.blob(f"data/{gcs_file_path}")

        # if not blob.exists():
        #     logging.info(f"No deletes file found in GCS for {date_str}")
        #     return None

        # content = blob.download_as_text()
        # rows = [line.strip().split('\t') for line in content.splitlines()]

        # return pd.DataFrame(rows, columns=["geoname_id", "name", "comment"])

    def get_deletes(self, date_str: str) -> pd.DataFrame | None:
        """
        Read ALL unarchived geonames delete files up to a given date
        from the inbox bucket.
        """
        prefix = "data/geonames/deletes/"
        blobs = self.bucket.list_blobs(prefix=prefix)

        all_rows = []

        for blob in blobs:
            file_name = blob.name.split("/")[-1]

            if not file_name.startswith("deletes-"):
                continue

            file_date = file_name.replace("deletes-", "").replace(".txt", "")

            if file_date <= date_str:
                logging.info(f"Loading deletes file: {file_name}")
                content = blob.download_as_text()
                rows = [line.strip().split("\t") for line in content.splitlines()]
                all_rows.extend(rows)

        if not all_rows:
            return None

        df = pd.DataFrame(all_rows, columns=["geoname_id", "name", "comment"])
        return df.drop_duplicates(subset=["geoname_id"])

    def archive_file(self, src_path: str, dest_path: str):
        """
        Archive a geonames file within GCS (move from inbox to archive bucket).
        """
        archive_geonames_file(src_path, dest_path)


    def prepare_and_upload_geonames_files(self) -> str:
        """
        Download and upload GeoNames files.

        Returns:
            target_date (YYYY-MM-DD)
        """

        current_utc_time = datetime.now(timezone.utc)
        target_date_str = (current_utc_time - timedelta(days=1)).strftime("%Y-%m-%d")

        expected_filenames = [
            f"modifications-{target_date_str}.txt",
            f"deletes-{target_date_str}.txt",
        ]

        for file_name in expected_filenames:
            gcs_folder = (
                "geonames/updates"
                if "modifications" in file_name
                else "geonames/deletes"
            )

            local_file_path = self._download_file(file_name)
            if not local_file_path:
                logging.info(
                    "File %s not found for download, skipping.", file_name
                )
                continue

            upload_geonames_file(
                source_file_path=local_file_path,
                destination_path=f"{gcs_folder}/{file_name}",
            )

        return target_date_str
