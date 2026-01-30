from airflow.exceptions import AirflowSkipException, AirflowFailException
from functools import wraps
import sqlalchemy


# -------------------------------------------------------------------
# Core lock operations
# -------------------------------------------------------------------

def acquire_resource_lock(engine, resource_key, owner):
    sql = """
        INSERT INTO resource_lock (
            resource_key, locked_by, status
        )
        VALUES (
            :resource_key, :locked_by, 'LOCKED'
        )
        ON CONFLICT (resource_key) DO NOTHING
        RETURNING resource_key
    """

    with engine.begin() as conn:
        result = conn.execute(
            sqlalchemy.text(sql),
            {"resource_key": resource_key, "locked_by": owner},
        ).fetchone()

    if not result:
        raise AirflowSkipException(
            f"Resource already locked or processed: {resource_key}"
        )


def update_resource_lock(engine, resource_key, status):
    sql = """
        UPDATE resource_lock
        SET
            status = :status,
            updated_at = CURRENT_TIMESTAMP
        WHERE resource_key = :resource_key
    """

    with engine.begin() as conn:
        conn.execute(
            sqlalchemy.text(sql),
            {"resource_key": resource_key, "status": status},
        )


# -------------------------------------------------------------------
# Guardrail: block pipeline if previous run failed or is still running
# -------------------------------------------------------------------

def block_if_previous_resource_failed(engine):
    """
    Blocks execution if any resource is in FAILED or LOCKED state.
    Enforces single-flight / strict sequential ingestion.
    """
    sql = """
        SELECT 1
        FROM resource_lock
        WHERE status IN ('FAILED', 'LOCKED')
        LIMIT 1
    """

    with engine.begin() as conn:
        result = conn.execute(sqlalchemy.text(sql)).fetchone()

    if result:
        raise AirflowFailException(
            "Previous resource failed or is still being processed. Pipeline blocked."
        )


# -------------------------------------------------------------------
# Decorator
# -------------------------------------------------------------------

def resource_lock(engine, key_arg="resource_key"):
    """
    Decorator to enforce DB-backed locking around a task function.

    key_arg = name of kwarg that uniquely identifies the resource
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            ti = kwargs["ti"]
            owner = ti.dag_id

            resource_key = kwargs.get(key_arg)
            if not resource_key:
                raise ValueError("Resource key not provided to lock decorator")

            # Acquire lock
            acquire_resource_lock(engine, resource_key, owner)

            try:
                result = func(*args, **kwargs)

                # Mark success
                update_resource_lock(engine, resource_key, "PROCESSED")
                return result

            except Exception:
                # Mark failure — lock is retained
                update_resource_lock(engine, resource_key, "FAILED")
                raise

        return wrapper

    return decorator
