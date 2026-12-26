# Защита лабораторных №3–7

Перед показом запустите оба приложения по [README](../README.md). Все команды ниже выполняются в PowerShell в корне проекта.

## ЛР3. Как доказать, что миграции выполняет Flyway?

```powershell
docker compose run --rm --no-deps flyway info
docker compose run --rm --no-deps flyway validate
docker compose exec -T db psql -U app_user -d defect_detection -c "SELECT version, description, success FROM flyway_schema_history ORDER BY installed_rank"
docker compose run --rm --no-deps flyway migrate
```

Покажите версии 1–3 со статусом Success на новой БД. Повторный запуск сообщает, что схема актуальна. Flyway сравнивает контрольные суммы с историей. Следующее изменение оформляют отдельным файлом V4. Для старой схемы есть [проверенный сценарий перехода](migration.md).

## ЛР4. Когда слушатель получит сообщение?

В одном терминале выполните `docker compose logs -f listener` и дождитесь сообщения об ожидании событий. В другом выполните

```powershell
$body = '{"image_filename":"steel.jpg","defect_class":"crack","confidence":0.97}'
$r = Invoke-RestMethod http://127.0.0.1:8000/defects/ -Method Post -ContentType application/json -Body $body
$r
Invoke-RestMethod "http://127.0.0.1:8000/defects/$($r.id)"
```

Сравните ID в ответе и сообщении слушателя. Вставка и `pg_notify` выполняются в одной транзакции. При откате событие не отправляется. Отключённый слушатель пропустит событие, поскольку LISTEN/NOTIFY не хранит очередь. Ctrl+C завершает просмотр логов.

## ЛР5. Где посмотреть документацию?

Откройте README на GitHub. Покажите команды запуска и три диаграммы Mermaid. На схеме последовательности проследите путь одного запроса вплоть до COMMIT и уведомления. В Swagger покажите ограничения confidence и фильтр по классу.

## ЛР6. Где приложение получает пароль?

```powershell
docker compose logs vault-init
docker compose exec -T api python -c "from app.vault import database_config; print(database_config()['dbname'])"
docker compose exec -T listener python -c "from app.vault import database_config; print(database_config()['host'])"
```

Покажите [политику](../vault/init.sh) и [клиент KV v2](../app/vault.py). Процессы получают значения `defect_detection` и `db` с помощью токена чтения. Токен передаётся через файл в томе только для чтения. Пароль используется для подключения к PostgreSQL. Не демонстрируйте содержимое `.env` и логи самого сервера Vault.

## ЛР7. Почему одной роли недостаточно?

Откройте [стенд](http://127.0.0.1:8001/). Проверьте просмотр D-101 днём от имени Анны, затем Ивана. У обоих роль оператора и допуск 1. Анна получает заключение, Иван получает отказ из-за другого цеха. Далее измените смену Веры для D-205. В журнале сравните решения. [Другие примеры и тесты](../abac_app/README.md).

## Автоматическая проверка

При работающем основном стенде и установленном Python 3.11+ выполните `py tests/smoke.py`. Тест добавит одну запись со случайным классом `demo_…`, проверит Flyway, чтение из Vault, запись, выборку, фильтр, статистику и получение события.

При проверке на Docker Desktop с PostgreSQL 17 и Flyway 11.13.2 все три миграции прошли на пустой схеме. На копии дампа после baseline V1 применились V2 и V3, сохранились строки 1 и 2. Сквозная проверка получила событие `1,demo_a47e2af5`. В отдельном приложении прошли шесть тестов. Результаты исходной версии до перехода на Flyway хранятся в [архиве](evidence.md).
