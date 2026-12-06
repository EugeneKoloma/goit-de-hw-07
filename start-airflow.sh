#!/usr/bin/env bash
set -euo pipefail

airflow db migrate
if ! airflow users list --output json | grep -q '"username": "goit"'; then
  airflow users create --username goit --password goit-local-admin \
    --firstname GoIT --lastname Student --role Admin --email goit@example.test
fi

airflow scheduler &
scheduler_pid=$!
trap 'kill "$scheduler_pid" "${webserver_pid:-$scheduler_pid}" 2>/dev/null || true' EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
airflow webserver --port 8080 &
webserver_pid=$!
wait -n "$scheduler_pid" "$webserver_pid"
