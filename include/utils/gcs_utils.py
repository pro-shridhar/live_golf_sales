from google.cloud import storage
import logging

ENV = "stage"
SOURCE_BUCKET = f"livgolf-{ENV}-sftp-incoming"
ARCHIVE_BUCKET = f"livgolf-{ENV}-archive"

def get_gcs_client():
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

def move_blob(
    source_bucket: str,
    source_path: str,
    destination_bucket: str,
    destination_path: str,
):
    """
    Move a GCS object by copy + delete.
    """
    client = get_gcs_client()

    src_bucket = client.bucket(source_bucket)
    dst_bucket = client.bucket(destination_bucket)

    blob = src_bucket.blob(source_path)

    src_bucket.copy_blob(
        blob,
        dst_bucket,
        destination_path
    )

    blob.delete()

    logging.info(
        "Moved GCS object | "
        f"FROM gs://{source_bucket}/{source_path} "
        f"TO gs://{destination_bucket}/{destination_path}"
    )
