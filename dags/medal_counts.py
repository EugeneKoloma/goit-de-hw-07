import os
import random
import time
from contextlib import contextmanager

import pendulum
import pymysql
from airflow import DAG
from airflow.operators.python import BranchPythonOperator, PythonOperator
from airflow.sensors.python import PythonSensor
from airflow.utils.trigger_rule import TriggerRule

MEDALS = ("Bronze", "Silver", "Gold")


@contextmanager
def database():
    with pymysql.connect(host=os.environ["MYSQL_HOST"], user=os.environ["MYSQL_USER"],
                         password=os.environ["MYSQL_PASSWORD"], database="olympic_dataset") as db:
        with db.cursor() as cursor:
            yield cursor
        db.commit()


def create_table():
    with database() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medal_counts (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                medal_type VARCHAR(10) NOT NULL,
                count BIGINT NOT NULL,
                created_at DATETIME(6) NOT NULL
            )
        """)


def choose_medal():
    return random.choice(MEDALS)


def branch(ti):
    return "count_" + ti.xcom_pull(task_ids="choose_medal").lower()


def count_medal(medal):
    with database() as cursor:
        cursor.execute("""
            INSERT INTO medal_counts (medal_type, count, created_at)
            SELECT %s, COUNT(*), UTC_TIMESTAMP(6)
            FROM athlete_event_results
            WHERE medal = %s
        """, (medal, medal))
        print(f"Inserted {medal} medal count", flush=True)


def pause(dag_run):
    seconds = float(dag_run.conf.get("delay_seconds", 0))
    if not 0 <= seconds <= 60:
        raise ValueError("delay_seconds must be between 0 and 60")
    time.sleep(seconds)


def check_recent():
    with database() as cursor:
        cursor.execute("""
            SELECT TIMESTAMPDIFF(MICROSECOND, created_at, UTC_TIMESTAMP(6)) / 1000000
            FROM medal_counts ORDER BY id DESC LIMIT 1
        """)
        row = cursor.fetchone()
    age = row[0] if row else None
    print(f"Latest row age: {age} seconds", flush=True)
    return age is not None and 0 <= age <= 30


with DAG("goit_hw07_medal_counts", schedule=None, catchup=False, max_active_runs=1,
         start_date=pendulum.datetime(2025, 1, 1, tz="UTC"), tags=["goit", "hw07"]) as dag:
    create = PythonOperator(task_id="create_table", python_callable=create_table)
    choose = PythonOperator(task_id="choose_medal", python_callable=choose_medal)
    select = BranchPythonOperator(task_id="branch", python_callable=branch)
    delay = PythonOperator(task_id="delay", python_callable=pause,
                           trigger_rule=TriggerRule.NONE_FAILED_MIN_ONE_SUCCESS)
    sensor = PythonSensor(task_id="verify_freshness", python_callable=check_recent,
                          poke_interval=1, timeout=5)

    create >> choose >> select
    for medal in MEDALS:
        count = PythonOperator(task_id="count_" + medal.lower(), python_callable=count_medal,
                               op_kwargs={"medal": medal})
        select >> count >> delay
    delay >> sensor
