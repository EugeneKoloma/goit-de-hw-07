FROM apache/airflow:2.10.5-python3.11
RUN pip install --no-cache-dir PyMySQL[rsa]==1.1.1
