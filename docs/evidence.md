> Архив проверки исходной версии до перехода на Flyway. Актуальные команды см. в [README](../README.md).

# Доказательства сквозного теста

Дата теста: 2026-12-03. Среда: Windows, PostgreSQL 19 (порт 5432), Python 3.14.7.

## (а) Ответ API на POST /defects/

Запрос:

```json
{
  "image_filename": "steel_001.jpg",
  "defect_class": "scratches",
  "confidence": 0.94,
  "bbox_x": 120.5,
  "bbox_y": 45.0,
  "bbox_w": 80.0,
  "bbox_h": 30.0,
  "comment": "тест"
}
```

Ответ `201 Created`:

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

## (б) Запись в таблице defect_detections

```sql
SELECT id, image_filename, defect_class, confidence,
       bbox_x, bbox_y, bbox_w, bbox_h, comment, detected_at
FROM defect_detections;
```

```
 id | image_filename | defect_class | confidence | bbox_x | bbox_y | bbox_w | bbox_h | comment |          detected_at
----+----------------+--------------+------------+--------+--------+--------+--------+---------+-------------------------------
  1 | steel_001.jpg  | scratches    |       0.94 |  120.5 |     45 |     80 |     30 | тест    | 2026-12-03 08:51:37.672535+05
```

Проверка кодировки: `encode(convert_to(comment,'UTF8'),'hex')` = `d182d0b5d181d182` («тест»).

## (в) Вывод listener.py

```
[2026-12-03 08:51:20] Слушатель запущен.
  БД:      defect_detection@localhost:5432
  Канал:   defect_detected
  Ожидание событий... (Ctrl+C для выхода)

[2026-12-03 08:51:37] Получено уведомление
  Канал:        defect_detected
  Payload:      '1,scratches'
  PID отправителя: 18192
  ID дефекта:   1
  Класс дефекта: scratches
------------------------------------------------------------
```

## (г) Alembic

```
$ alembic history
<base> -> de7ff5150a04 (head), Create defect_detections table

$ alembic upgrade head
INFO  [alembic.runtime.migration] Running upgrade  -> de7ff5150a04, Create defect_detections table
```

Файл миграции: `alembic/versions/de7ff5150a04_create_defect_detections_table.py`.

## Дополнительно проверенные эндпоинты

| Запрос | Результат |
| --- | --- |
| `GET /` | 200, `{"service":"Defect Detection API","status":"ok","docs":"/docs"}` |
| `GET /defects/` | 200, список из 1 записи |
| `GET /defects/1` | 200, запись целиком |
| `GET /defects/999` | 404 Not Found |
| `GET /stats/` | 200, `{"total":1,"by_class":[{"defect_class":"scratches","count":1}]}` |

## Повторная проверка 04.12.2026

После перезапуска PostgreSQL и сервисов тест повторён на чистом стенде.

- `alembic current` → `de7ff5150a04 (head)`;
- таблица `alembic_version` в БД содержит `de7ff5150a04`;
- `POST /defects/` вернул запись `id=2` (`steel_002.jpg`, `crack`, 0.88);
- слушатель получил событие:

```
[2026-12-04 16:51:49] Получено уведомление
  Канал:        defect_detected
  Payload:      '2,crack'
  ID дефекта:   2
  Класс дефекта: crack
```

Содержимое таблицы:

```
 id | image_filename | defect_class | confidence |         comment
----+----------------+--------------+------------+--------------------------
  1 | steel_001.jpg  | scratches    |       0.94 | тест
  2 | steel_002.jpg  | crack        |       0.88 | повторная проверка 04.12
```

## Проверка схем Mermaid

Все три диаграммы из README прогнаны через рендерер Mermaid:

| Схема | Результат |
| --- | --- |
| `graph LR` (архитектура) | HTTP 200, PNG 39 КБ |
| `sequenceDiagram` (обнаружение дефекта) | HTTP 200, PNG 88 КБ |
| `erDiagram` (схема БД) | HTTP 200, PNG 62 КБ |
