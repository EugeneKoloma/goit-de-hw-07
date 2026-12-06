# ДЗ №7 · Airflow і MySQL

```sh
docker compose up -d --build
docker compose exec -T airflow python seed_mysql.py athlete_event_results
```

Відкрийте http://localhost:8087. Локальний логін `goit`, пароль `goit-local-admin`. У DAG `goit_hw07_medal_counts` виконайте два запуски по черзі. Можна зробити це через UI або CLI.

```sh
docker compose exec -T airflow airflow dags trigger goit_hw07_medal_counts --conf '{"delay_seconds":0}'
# Дочекайтеся завершення першого запуску
docker compose exec -T airflow airflow dags trigger goit_hw07_medal_counts --conf '{"delay_seconds":35}'
```

Зніміть Graph обох запусків і лог `verify_freshness` із віком рядка для кожного. Другий запуск навмисно завершується з помилкою сенсора. Покажіть таблицю зі значеннями, які додав розгалужений DAG.

```sh
docker compose exec mysql mysql -ugoit -p olympic_dataset -e \
  'SELECT id, medal_type, count, created_at FROM medal_counts ORDER BY id DESC LIMIT 10'
```

Локальний пароль MySQL для запиту `goit-local-db`. Початкові рядки завантажуються з публічного набору GoIT у локальну таблицю `olympic_dataset.athlete_event_results`.

Документ містить результати MySQL, обидва графи і логи сенсора. Команда `bash package.sh` збирає код і документ в архів `ДЗ7_Kolomiiets_Yevhenii_Mykolaiovych.zip` для LMS.
