# Учёт дефектов стальных изделий (ВКР)

Учебный backend-сервис для регистрации дефектов, найденных ML-моделью на
фотографиях стальных изделий. Сервис хранит результаты в PostgreSQL,
а о новых дефектах сообщает другим приложениям через
`LISTEN/NOTIFY` — штатный механизм асинхронных уведомлений PostgreSQL.

Декомпозиция задач ВКР и статус выполнения практических заданий №3–№5:
[docs/decomposition.md](docs/decomposition.md).

## Возможности

- REST API на FastAPI (автодокументация OpenAPI/Swagger);
- хранение записей о дефектах в PostgreSQL через SQLAlchemy ORM;
- миграции схемы БД через Alembic;
- асинхронные уведомления: backend делает `NOTIFY defect_detected`,
  отдельный процесс `listener.py` делает `LISTEN defect_detected` и печатает события;
- валидация входных данных через Pydantic.

## Стек

| Слой | Технология |
| --- | --- |
| Язык | Python 3.11+ |
| Web-фреймворк | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.0 |
| Драйвер БД | psycopg2-binary |
| БД | PostgreSQL 16+ (проверено на 19) |
| Миграции | Alembic |
| Валидация | Pydantic v2 |
| Уведомления | PostgreSQL LISTEN/NOTIFY |

## Структура проекта

```
PythonProject/
├── app/
│   ├── __init__.py
│   ├── database.py      # engine, SessionLocal, Base, get_db()
│   ├── models.py        # ORM-модель DefectDetection
│   ├── schemas.py       # Pydantic-схемы DefectCreate / DefectResponse
│   └── main.py          # FastAPI-приложение и эндпоинты
├── alembic/
│   ├── env.py           # подключение моделей к autogenerate
│   └── versions/        # файлы миграций
├── db/
│   └── defect_detection.sql   # дамп схемы и тестовых данных
├── docs/
│   ├── decomposition.md       # декомпозиция задач и статус заданий №3–№5
│   └── evidence.md            # доказательства сквозного теста
├── alembic.ini          # строка подключения к БД
├── listener.py          # отдельное приложение-слушатель LISTEN/NOTIFY
├── requirements.txt
├── setup.ps1            # venv + зависимости + миграции
├── start_postgres.ps1   # запуск локального кластера PostgreSQL (см. ниже)
└── README.md
```

## Архитектура системы

```mermaid
graph LR
    MOBILE["Мобильное приложение<br/>(съёмка изделия)"]
    ML["ML-модель<br/>(детекция дефектов)"]
    API["FastAPI backend<br/>POST /defects/"]
    DB[("PostgreSQL<br/>defect_detections")]
    LISTENER["Listener<br/>LISTEN defect_detected"]

    MOBILE -- "фото изделия" --> ML
    ML -- "класс, confidence, bbox" --> API
    API -- "INSERT + pg_notify()" --> DB
    DB -- "NOTIFY defect_detected" --> LISTENER
    LISTENER -- "событие о дефекте" --> MOBILE
```

## Процесс обнаружения дефекта

```mermaid
sequenceDiagram
    autonumber
    participant M as Мобильное приложение
    participant ML as ML-модель
    participant API as FastAPI backend
    participant DB as PostgreSQL
    participant L as Listener

    M->>ML: Фото стального изделия
    ML->>ML: Инференс модели
    ML->>API: POST /defects/ с классом, confidence и bbox
    API->>API: Валидация Pydantic
    API->>DB: BEGIN, INSERT и pg_notify в одной транзакции
    DB-->>API: COMMIT и id записи
    API-->>ML: 201 Created и JSON записи
    DB-->>L: NOTIFY defect_detected с payload id,class
    L->>L: Печать события: время, канал, id, класс
    L-->>M: Обработка события, например push-уведомление
```

## Схема базы данных

```mermaid
erDiagram
    DEFECT_DETECTIONS {
        integer id PK "Первичный ключ"
        varchar image_filename "Имя файла изображения, NOT NULL"
        varchar defect_class "Класс дефекта, NOT NULL"
        double confidence "Уверенность 0..1, NOT NULL"
        double bbox_x "X рамки, NULL"
        double bbox_y "Y рамки, NULL"
        double bbox_w "Ширина рамки, NULL"
        double bbox_h "Высота рамки, NULL"
        text comment "Комментарий, NULL"
        timestamptz detected_at "Время обнаружения, default now()"
    }
```

## Развёртывание (PowerShell)

### 1. PostgreSQL

Убедитесь, что служба PostgreSQL запущена и слушает порт 5432:

```powershell
Get-Service *postgres*
netstat -ano | findstr ":5432"
```

Создайте базу и пользователя (пароль суперпользователя `1`):

```powershell
$env:PGPASSWORD="1"
psql -U postgres -h localhost -c "CREATE USER app_user WITH PASSWORD '1';"
psql -U postgres -h localhost -c "CREATE DATABASE defect_detection OWNER app_user;"
psql -U postgres -h localhost -d defect_detection -c "GRANT ALL ON SCHEMA public TO app_user;"
```

Проверка подключения приложения:

```powershell
$env:PGPASSWORD="1"
psql -U app_user -h localhost -d defect_detection -c "SELECT current_user;"
```

### 2. Виртуальное окружение и зависимости

```powershell
cd C:\Users\apogr\PycharmProjects\PythonProject
py -3.14 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> На этой машине команда `python` вне venv указывает на заглушку Microsoft Store,
> поэтому venv создаётся через `py -3.14` (или `py -3.11`, если установлен 3.11).
> Если PowerShell блокирует `Activate.ps1`, выполните один раз:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, либо запускайте
> интерпретатор напрямую: `.\venv\Scripts\python.exe ...`.

### 3. Миграции

```powershell
alembic upgrade head
alembic history
```

Проверить, что таблица создана:

```powershell
$env:PGPASSWORD="1"
psql -U app_user -h localhost -d defect_detection -c "\d defect_detections"
```

### 4. Запуск (два терминала)

Терминал 1 — API:

```powershell
cd C:\Users\apogr\PycharmProjects\PythonProject
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Терминал 2 — слушатель уведомлений:

```powershell
cd C:\Users\apogr\PycharmProjects\PythonProject
.\venv\Scripts\Activate.ps1
python listener.py
```

Swagger UI: <http://127.0.0.1:8000/docs>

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

Вариант 2 — `curl.exe` (синтаксис для cmd.exe / Git Bash; в PowerShell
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

В терминале слушателя появится:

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

## Перенос на другой компьютер

Папки `venv` и `.venv` в архив **не входят** — виртуальное окружение не переносимо,
его нужно создать заново на новом месте.

1. Установите PostgreSQL (пароль суперпользователя `1`), запустите службу.
2. Создайте БД и пользователя (SQL из раздела «Развёртывание»).
3. Выполните `.\setup.ps1` — он создаст venv, поставит зависимости и применит миграции.
4. Либо, чтобы получить уже заполненную БД, восстановите дамп:
   ```powershell
   $env:PGPASSWORD="1"
   psql -U app_user -h localhost -d defect_detection -f db\defect_detection.sql
   ```
5. Запустите сервер и слушатель в двух терминалах (см. выше).

Доказательства прохождения теста (ответы API, SQL, вывод listener, Alembic)
лежат в `docs/evidence.md`.

## Особенности текущей машины

> Этот раздел относится только к компьютеру, на котором готовилась работа.
> На другом ПК достаточно стандартной установки PostgreSQL.

На этом компьютере системная установка PostgreSQL 19 повреждена: в
`C:\Program Files\PostgreSQL\19\bin` отсутствуют `postgres.exe` и `pg_ctl.exe`,
поэтому служба `postgresql-x64-19` не запускается (ошибка «не удалось войти в систему»).
Чтобы не трогать системные каталоги, рядом развёрнут отдельный кластер:

- бинарники: `%LOCALAPPDATA%\opencode-pgsql\pgsql\bin`;
- данные: `%LOCALAPPDATA%\opencode-pgsql\data`;
- порт: 5432; суперпользователь `postgres`, пароль `1`;
- запуск: `.\start_postgres.ps1`; остановка: `pg_ctl -D $env:LOCALAPPDATA\opencode-pgsql\data stop`.

После перезагрузки компьютера кластер нужно запустить снова (или настроить
автозапуск, см. `start_postgres.ps1`). Полноценное лечение — переустановить
PostgreSQL 19 из `%USERPROFILE%\Downloads\postgresql-19.0-2-windows-x64.exe`
(тип установки — как служба Windows), после чего использовать стандартный путь.
