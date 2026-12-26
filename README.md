# Учёт дефектов стальных изделий

Сервис ВКР принимает результаты детекции на фотографиях, сохраняет их в PostgreSQL и отправляет уведомления отдельному процессу. Для проверки достаточно передать JSON с результатом модели. Обучение и запуск самой модели в этот сервис не входят.

[Декомпозиция ВКР](docs/decomposition.md) · [Сценарий защиты](docs/defense.md) · [Переход со старой БД](docs/migration.md)

| ЛР | Что показать |
| --- | --- |
| 3 | [Три миграции Flyway](flyway/sql) и таблицу `flyway_schema_history` |
| 4 | [FastAPI](app/main.py) и [слушатель PostgreSQL](listener.py) |
| 5 | Инструкцию, примеры запросов и три схемы ниже |
| 6 | [Загрузку параметров из Vault KV v2](app/vault.py) и [политику чтения](vault/init.sh) |
| 7 | [Самостоятельный стенд ABAC](abac_app/README.md) с собственным Compose |

## Запуск в Windows

Установите и запустите Docker Desktop в режиме Linux-контейнеров. В PowerShell перейдите в корень репозитория. При первом запуске нужен интернет для загрузки образов.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
docker compose ps -a
docker compose -f abac_app/compose.yaml up -d --build
```

Откройте [Swagger основного API](http://127.0.0.1:8000/docs) и [стенд ABAC](http://127.0.0.1:8001/). Сервисы `flyway` и `vault-init` завершаются с кодом 0 после подготовки схемы и секретов. Убедитесь, что `listener` запущен, прежде чем отправлять событие.

Скрипт создаёт локальный `.env` со случайными значениями при отсутствии файла и запускает `docker compose up -d --build`. На других ОС можно заполнить обе переменные по образцу [.env.example](.env.example) разными случайными шестнадцатеричными строками и запустить Compose вручную. Не публикуйте `.env` и полный вывод `docker compose config` или лог сервера Vault.

Используется новая БД в томе `pgdata`. Локальная установка PostgreSQL и архивный дамп при запуске не затрагиваются. Не меняйте пароль в `.env` без согласованной смены пароля роли PostgreSQL. Остановка с сохранением данных БД выполняется так

```powershell
docker compose down
docker compose -f abac_app/compose.yaml down
```

## Архитектура

```mermaid
flowchart LR
    Client["Клиент с результатом модели"] -->|JSON| API["FastAPI + SQLAlchemy"]
    Init["vault-init"] -->|KV v2 и политика| Vault["HashiCorp Vault"]
    API -->|Чтение секрета| Vault
    Listener["listener.py"] -->|Чтение секрета| Vault
    Flyway -->|V1–V3| DB[("PostgreSQL 17")]
    API -->|INSERT и pg_notify| DB
    DB -->|Событие после COMMIT| Listener
```

Контейнеры API и слушателя получают адрес Vault и путь к файлу с токеном. При старте они читают `secret/data/defects/db`. Там лежат адрес, порт, имя базы, логин и пароль. SQLAlchemy формирует URL из отдельных полей, а слушатель передаёт их в psycopg2. Без секрета процессы не запускаются.

Это локальный учебный режим Vault dev с HTTP внутри сети Compose. Для первичной настройки пароль получают PostgreSQL, Flyway и `vault-init`. Токен администратора нужен серверу Vault и `vault-init`. Приложения используют токен с правом чтения одного пути на 24 часа. Содержимое Vault теряется при перезапуске сервера. Для повторной инициализации выполните `docker compose down` и снова запустите `setup.ps1`. Для промышленной среды потребуются постоянное хранилище Vault, TLS и отдельная аутентификация сервисов.

## Запись и доставка события

```mermaid
sequenceDiagram
    participant C as Клиент
    participant A as API
    participant P as PostgreSQL
    participant L as Слушатель
    L->>P: LISTEN defect_detected
    C->>A: POST /defects/
    A->>P: INSERT
    P-->>A: id
    A->>P: pg_notify с id и классом
    A->>P: COMMIT
    P-->>L: defect_detected
    A-->>C: 201 и запись со статусом new
```

## Схема БД после V3

```mermaid
erDiagram
    defect_detections {
        int id PK
        varchar image_filename
        varchar defect_class
        float confidence
        float bbox_x
        float bbox_y
        float bbox_w
        float bbox_h
        text comment
        timestamptz detected_at
        varchar status
    }
    flyway_schema_history {
        int installed_rank PK
        varchar version
        varchar description
        int checksum
        boolean success
    }
```

Для служебной таблицы показаны основные поля. История миграций не связана с отдельными дефектами. Допустимые статусы — `new`, `confirmed`, `rejected`. API создаёт записи со статусом `new`.

## Руководство пользователя

### Проверка сервиса

```powershell
curl.exe http://127.0.0.1:8000/
```

### Создать запись о дефекте

Вариант 1 — PowerShell (`Invoke-RestMethod`; корректно передаёт кириллицу):

```powershell
$body = '{"image_filename":"steel_001.jpg","defect_class":"scratches","confidence":0.94,"bbox_x":120.5,"bbox_y":45.0,"bbox_w":80.0,"bbox_h":30.0,"comment":"тест"}'
Invoke-RestMethod -Uri "http://127.0.0.1:8000/defects/" -Method Post `
  -ContentType "application/json; charset=utf-8" `
  -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
```

Вариант 2 — `curl.exe` (синтаксис для cmd.exe; в PowerShell
кавычки внутри JSON нужно экранировать обратным слэшем):

```bat
curl -X POST http://127.0.0.1:8000/defects/ ^
  -H "Content-Type: application/json" ^
  -d "{\"image_filename\":\"steel_001.jpg\",\"defect_class\":\"scratches\",\"confidence\":0.94,\"bbox_x\":120.5,\"bbox_y\":45.0,\"bbox_w\":80.0,\"bbox_h\":30.0,\"comment\":\"test\"}"
```

Ответ (пример):

```json
{
  "id": 1,
  "status": "new",
  "image_filename": "steel_001.jpg",
  "defect_class": "scratches",
  "confidence": 0.94,
  "bbox_x": 120.5,
  "bbox_y": 45.0,
  "bbox_w": 80.0,
  "bbox_h": 30.0,
  "comment": "тест",
  "detected_at": "2026-12-03T08:51:37.672535+05:00"
}
```

В журнале `docker compose logs listener` появится сообщение вида

```
[2026-12-03 08:51:37] Получено уведомление
  Канал:        defect_detected
  Payload:      '1,scratches'
  PID отправителя: 18192
  ID дефекта:   1
  Класс дефекта: scratches
```

### Список записей и фильтр

```powershell
curl.exe "http://127.0.0.1:8000/defects/"
curl.exe "http://127.0.0.1:8000/defects/?limit=10&defect_class=scratches"
```

### Одна запись по id

```powershell
curl.exe "http://127.0.0.1:8000/defects/1"
```

### Сводка по классам дефектов

```powershell
curl.exe "http://127.0.0.1:8000/stats/"
```

## API

| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/` | Проверка работоспособности |
| POST | `/defects/` | Создать запись о дефекте (201) |
| GET | `/defects/` | Список записей (`skip`, `limit`, `defect_class`) |
| GET | `/defects/{id}` | Одна запись (404, если нет) |
| GET | `/stats/` | Всего записей и распределение по классам |

## Как устроены уведомления

1. Backend внутри одной транзакции выполняет `INSERT` и `pg_notify('defect_detected', '<id>,<class>')`.
2. При `COMMIT` PostgreSQL рассылает уведомление всем активным `LISTEN`-подписчикам.
3. `listener.py` находится в режиме autocommit, поэтому `LISTEN` работает сразу,
   а `select()` освобождает CPU, пока событий нет.
4. Payload разбирается по первой запятой: `<id>,<defect_class>`.
