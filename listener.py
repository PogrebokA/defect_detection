"""Приложение-слушатель событий PostgreSQL (LISTEN/NOTIFY).

Это отдельный процесс, не связанный с FastAPI. Он подключается к той же БД,
выполняет LISTEN defect_detected и в бесконечном цикле печатает все приходящие
уведомления: время, канал, payload, разобранные id и класс дефекта.

Запуск:
    python listener.py

Остановка:
    Ctrl+C
"""

import select
import sys
from datetime import datetime

import psycopg2
import psycopg2.extensions

# Параметры подключения к PostgreSQL (те же, что у backend'а)
DB_CONFIG = {
    "dbname": "defect_detection",
    "user": "app_user",
    "password": "1",
    "host": "localhost",
    "port": 5432,
}

# Канал, который слушаем
CHANNEL = "defect_detected"

# Таймаут ожидания события в select(), секунды.
# Нужен, чтобы цикл мог реагировать на Ctrl+C на Windows.
WAIT_TIMEOUT = 5.0


def parse_payload(payload: str) -> tuple[str, str]:
    """Разобрать payload вида "<id>,<defect_class>".

    Класс дефекта может содержать запятые, поэтому делим строку только
    по первой запятой. Если формат неожиданный — возвращаем как есть.
    """
    defect_id, _, defect_class = payload.partition(",")
    return defect_id.strip(), defect_class.strip()


def connect() -> psycopg2.extensions.connection:
    """Подключиться к БД в режиме autocommit и встать на прослушивание канала."""
    conn = psycopg2.connect(**DB_CONFIG)
    # LISTEN работает только вне управляемой транзакции
    conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_AUTOCOMMIT)
    with conn.cursor() as cur:
        cur.execute(f"LISTEN {CHANNEL};")
    return conn


def main() -> None:
    """Основной цикл: ждём уведомления и печатаем их в консоль."""
    # Чтобы русский текст корректно печатался в консоли Windows
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Слушатель запущен.")
    print(f"  БД:      {DB_CONFIG['dbname']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}")
    print(f"  Канал:   {CHANNEL}")
    print("  Ожидание событий... (Ctrl+C для выхода)\n")

    conn = connect()
    try:
        while True:
            # select() ждёт появления данных в сокете заданное время
            if not select.select([conn], [], [], WAIT_TIMEOUT)[0]:
                continue  # событий нет — просто продолжаем цикл

            # Забираем все накопившиеся уведомления из сокета
            conn.poll()
            while conn.notifies:
                notify = conn.notifies.pop(0)
                received_at = datetime.now()
                defect_id, defect_class = parse_payload(notify.payload)

                print(f"[{received_at:%Y-%m-%d %H:%M:%S}] Получено уведомление")
                print(f"  Канал:        {notify.channel}")
                print(f"  Payload:      {notify.payload!r}")
                print(f"  PID отправителя: {notify.pid}")
                print(f"  ID дефекта:   {defect_id}")
                print(f"  Класс дефекта: {defect_class}")
                print("-" * 60, flush=True)
    except KeyboardInterrupt:
        print("\nСлушатель остановлен пользователем.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
