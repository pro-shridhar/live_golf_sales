from datetime import datetime, timedelta
import sqlalchemy
from airflow import DAG
from airflow.operators.dummy import DummyOperator
from airflow.operators.python import PythonOperator, BranchPythonOperator
from google.cloud.sql.connector import Connector
import smtplib
from email.message import EmailMessage

JOB_NAME = "plan_missing_alert"

PROJECT_ID = "project_id"
REGION = "region"
INSTANCE = "db_instance"
DB_USER = "db_user"
DB_PASS = "db_pass"
DB_NAME = "db_name"

ALERT_EMAILS = ["abc@gmail.com"]

NEW_PLANS_SQL = """
SELECT DISTINCT plan_id, plan_name
FROM plans_v1
WHERE plan_id NOT IN (SELECT plan_id FROM event_plans);
"""

default_args = {
    "owner": "data-engineer",
    "depends_on_past": False,
    "email_on_failure": True,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

_connector = None

def get_engine():
    global _connector
    if _connector is None:
        _connector = Connector()

    instance_connection_name = f"{PROJECT_ID}:{REGION}:{INSTANCE}"

    def getconn():
        return _connector.connect(
            instance_connection_name,
            "pg8000",
            user=DB_USER,
            password=DB_PASS,
            db=DB_NAME,
        )

    engine = sqlalchemy.create_engine(
        "postgresql+pg8000://",
        creator=getconn,
    )
    return engine

def check_new_plans(**kwargs):
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(sqlalchemy.text(NEW_PLANS_SQL)).fetchall()

    plans = []
    for row in result:
        try:
            plan_id = row["plan_id"]
            plan_name = row["plan_name"]
        except Exception:
            plan_id, plan_name = row[0], row[1]
        plans.append({"plan_id": plan_id, "plan_name": plan_name})

    if plans:
        html_lines = [
            "<p><b>New Plans Found!</b></p>",
            "<p>The following plans exist in <code>plans_v1</code> but are missing from <code>event_plans</code>:</p>",
            "<ul>",
        ]
        for p in plans:
            html_lines.append(f"<li><b>{p['plan_id']}</b> â€” {p['plan_name']}</li>")
        html_lines.append("</ul>")
        html_body = "\n".join(html_lines)
    else:
        html_body = "<p>No new plans found. âœ…</p>"

    return {"plans": plans, "html": html_body}

def decide_branch(**kwargs):
    xcom = kwargs["ti"].xcom_pull(task_ids="check_new_plans") or {}
    plans = xcom.get("plans", [])
    if plans:
        return "send_plan_alert"
    return "no_new_plans"

def send_email_smtp(**kwargs):
    """Send email using raw smtplib (SES credentials)."""
    smtp_host = "email-smtp.us-west-2.amazonaws.com"
    smtp_port = 587
    smtp_user = "smtp_iser"
    smtp_pass = "smtp_pass"

    ti = kwargs["ti"]
    xcom = ti.xcom_pull(task_ids="check_new_plans") or {}
    html_body = xcom.get("html", "<p>No plans found.</p>")

    msg = EmailMessage()
    msg["Subject"] = "[ALERT] New plans missing in event_plans"
    msg["From"] = "xyz@gmail.com"
    msg["To"] = ", ".join(ALERT_EMAILS)
    msg.set_content("This email requires an HTML capable client.")
    msg.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)

with DAG(
    dag_id="plan_missing_alert_hourly",
    default_args=default_args,
    description="Every hour: alert if plans_v1 contains plans not present in event_plans",
    schedule_interval="@hourly",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["alerts", "etl"],
) as dag:

    start = DummyOperator(task_id="start")

    check_new_plans_task = PythonOperator(
        task_id="check_new_plans",
        python_callable=check_new_plans,
    )

    decide = BranchPythonOperator(
        task_id="decide_branch",
        python_callable=decide_branch,
    )

    send_plan_alert = PythonOperator(
        task_id="send_plan_alert",
        python_callable=send_email_smtp,
    )

    no_new_plans = DummyOperator(task_id="no_new_plans")
    end = DummyOperator(task_id="end", trigger_rule="none_failed_or_skipped")

    start >> check_new_plans_task >> decide
    decide >> send_plan_alert >> end
    decide >> no_new_plans >> end