import csv
import os
from itertools import islice
from pathlib import Path
from urllib.request import urlretrieve

import pymysql


SOURCE = "https://ftp.goit.study/neoversity"
TABLES = {
    "athlete_bio": {
        "athlete_id": "BIGINT NOT NULL",
        "name": "TEXT",
        "sex": "VARCHAR(20)",
        "born": "TEXT",
        "height": "VARCHAR(40)",
        "weight": "VARCHAR(40)",
        "country": "TEXT",
        "country_noc": "VARCHAR(24)",
        "description": "LONGTEXT",
        "special_notes": "LONGTEXT",
    },
    "athlete_event_results": {
        "edition": "TEXT",
        "edition_id": "BIGINT",
        "country_noc": "VARCHAR(24)",
        "sport": "VARCHAR(100)",
        "event": "TEXT",
        "result_id": "BIGINT",
        "athlete": "TEXT",
        "athlete_id": "BIGINT",
        "pos": "TEXT",
        "medal": "VARCHAR(20)",
        "isTeamSport": "VARCHAR(10)",
    },
}


def connect():
    return pymysql.connect(host=os.getenv("MYSQL_HOST", "mysql"),
                           user=os.getenv("MYSQL_USER", "goit"),
                           password=os.environ["MYSQL_PASSWORD"],
                           database="olympic_dataset", charset="utf8mb4")


def seed(table, cursor):
    cursor.execute("SHOW TABLES LIKE %s", (table,))
    if cursor.fetchone():
        print(f"{table} already loaded", flush=True)
        return
    path = Path("/tmp") / f"{table}.csv"
    urlretrieve(f"{SOURCE}/{table}.csv", path)
    columns = TABLES[table]
    staging = f"{table}__loading"
    cursor.execute(f"DROP TABLE IF EXISTS `{staging}`")
    ddl = ", ".join(f"`{name}` {kind}" for name, kind in columns.items())
    cursor.execute(f"CREATE TABLE `{staging}` ({ddl}, INDEX (athlete_id))")
    fields = ", ".join(f"`{name}`" for name in columns)
    placeholders = ", ".join("%s" for _ in columns)
    statement = f"INSERT INTO `{staging}` ({fields}) VALUES ({placeholders})"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = (tuple(row[name] or None for name in columns) for row in reader)
        total = 0
        while batch := list(islice(rows, 1000)):
            cursor.executemany(statement, batch)
            total += len(batch)
    cursor.execute(f"RENAME TABLE `{staging}` TO `{table}`")
    print(f"{table}: {total} source rows", flush=True)


if __name__ == "__main__":
    import sys

    with connect() as connection, connection.cursor() as cursor:
        for table in sys.argv[1:] or TABLES:
            seed(table, cursor)
        connection.commit()
