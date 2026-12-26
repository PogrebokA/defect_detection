# ЛР3. Переход на Flyway

На пустой БД достаточно запустить `setup.ps1`. Flyway выполняет SQL в порядке версий. V1 повторяет схему прежней ревизии `de7ff5150a04`. V2 заменяет дублирующий индекс первичного ключа индексом по времени обнаружения. V3 добавляет статус с ограничением и значением `new` для старых и новых строк.

## Проверка на копии старой БД

Сначала запустите основной стенд по [инструкции](../README.md). Для проверки используйте отдельное свободное имя базы. Команды ниже рассчитаны на [архивный дамп](../db/defect_detection.sql) из репозитория. Если команда завершилась ошибкой, остановитесь и проверьте её вывод. Не восстанавливайте дамп поверх заполненной базы.

```powershell
docker compose exec -T db createdb -U app_user legacy_demo
docker compose cp db/defect_detection.sql db:/tmp/legacy.sql
docker compose exec -T db psql -U app_user -d legacy_demo -v ON_ERROR_STOP=1 -f /tmp/legacy.sql
docker compose exec -T db psql -U app_user -d legacy_demo -c "SELECT version_num FROM public.alembic_version"
docker compose exec -T db psql -U app_user -d legacy_demo -c "\d public.defect_detections"
docker compose exec -T db psql -U app_user -d legacy_demo -c "SELECT id, comment FROM public.defect_detections ORDER BY id"
```

Сверьте ревизию `de7ff5150a04`, столбцы и оба дополнительных индекса с [V1](../flyway/sql/V1__create_defect_detections.sql). В архиве ожидаются две записи. Только при совпадении схемы укажите Flyway, что первая версия уже существует. Команда `baseline` регистрирует исходную версию без выполнения SQL из V1. Автоматический baseline отключён.

```powershell
$env:FLYWAY_URL = "jdbc:postgresql://db:5432/legacy_demo"
try {
    docker compose run --rm --no-deps flyway -baselineVersion=1 baseline
    if ($LASTEXITCODE) { throw "Baseline failed" }
    docker compose run --rm --no-deps flyway migrate
    if ($LASTEXITCODE) { throw "Migration failed" }
    docker compose run --rm --no-deps flyway info
} finally {
    Remove-Item Env:FLYWAY_URL
}
docker compose exec -T db psql -U app_user -d legacy_demo -c "SELECT id, comment, status FROM public.defect_detections ORDER BY id"
```

Обе записи должны сохранить идентификаторы и комментарии и получить статус `new`. Старая таблица `alembic_version` остаётся для сверки. Историю новых версий ведёт только Flyway. API продолжает работать с `defect_detection`.

Для переноса собственных данных подготовьте свежую резервную копию `pg_dump` в формате SQL без владельцев и привилегий, проверьте восстановление и соответствие V1. Используйте совместимую версию PostgreSQL. Чтобы запустить API на перенесённых данных, создайте отдельный проект Compose с новым томом и своим `.env`, поднимите только `docker compose up -d db`, восстановите дамп в пустую `defect_detection` и выполните проверку, `baseline` и `migrate` для этой базы. Остановите прежний стенд перед запуском нового на том же порту. Сохраните исходную БД до сверки результатов.
