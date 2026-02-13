
from google.cloud import storage
import logging

ENV = "stage"

GEONAMES_SOURCE_BUCKET = "us-central1-livgolf-compo-a33b866c-bucket"
GEONAMES_SOURCE_PREFIX = "data"
SOURCE_BUCKET = f"livgolf-{ENV}-sftp-incoming"
ARCHIVE_BUCKET = f"livgolf-{ENV}-archive"


def get_gcs_client() -> storage.Client:
    """Return a new GCS client."""
    return storage.Client()


def pick_oldest_blob(bucket_name, prefix, exclude_directories=True):
    client = get_gcs_client()
    blobs = client.list_blobs(bucket_name, prefix=prefix)

    files = [
        b for b in blobs
        if not (exclude_directories and b.name.endswith("/"))
    ]

    if not files:
        return None

    oldest_blob = min(files, key=lambda b: b.time_created)
    logging.info(
        "Picked oldest blob from gs://%s/%s -> %s",
        bucket_name,
        prefix,
        oldest_blob.name,
    )

    return oldest_blob.name

# def move_blob(
#     source_bucket: str,
#     source_path: str,
#     destination_bucket: str,
#     destination_path: str,
# ):
#     """
#     Move a GCS object by copy + delete.
#     """
#     client = get_gcs_client()

#     src_bucket = client.bucket(source_bucket)
#     dst_bucket = client.bucket(destination_bucket)

#     blob = src_bucket.blob(source_path)

#     src_bucket.copy_blob(
#         blob,
#         dst_bucket,
#         destination_path
#     )

#     blob.delete()

#     logging.info(
#         "Moved GCS object | "
#         f"FROM gs://{source_bucket}/{source_path} "
#         f"TO gs://{destination_bucket}/{destination_path}"
#     )

def upload_geonames_file(
    source_file_path: str,
    destination_path: str,
) -> None:
    client = get_gcs_client()
    bucket = client.bucket(GEONAMES_SOURCE_BUCKET)

    full_gcs_path = f"{GEONAMES_SOURCE_PREFIX}/{destination_path}"
    blob = bucket.blob(full_gcs_path)

    logging.info(
        "Uploading geonames file | FROM  %s TO gs://%s/%s",
        source_file_path,
        GEONAMES_SOURCE_BUCKET,
        full_gcs_path,
    )

    blob.upload_from_filename(source_file_path)

    logging.info(
        "Upload successful | gs://%s/%s",
        GEONAMES_SOURCE_BUCKET,
        full_gcs_path,
    )


def list_blobs_with_prefix(bucket_name: str, prefix: str) -> list[str]:
    """
    Lists all blob names in the specified GCS bucket with the given prefix.
    Returns a list of full blob paths (including prefix).
    """
    storage_client = storage.Client()
    blobs = storage_client.list_blobs(bucket_name, prefix=prefix)
    return [blob.name for blob in blobs]
