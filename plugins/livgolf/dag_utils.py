from airflow.models import Variable

def get_schedule_interval(default_schedule):
    """
    Returns None if MANUAL_RUN=1, else returns the given default schedule.

    Usage:
        from airflow_utils import get_schedule_interval

        @dag(schedule_interval=get_schedule_interval("@daily"), ...)
        def my_dag():
            ...
    """
    manual_run = Variable.get("MANUAL_RUN", default_var="0")
    if manual_run == "1":
        return None  # No schedule, DAG only runs manually
    return default_schedule
