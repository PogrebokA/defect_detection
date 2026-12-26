"""Чтение параметров PostgreSQL из Vault KV v2 при старте процесса."""

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def database_config() -> dict:
    token = Path(os.environ["VAULT_TOKEN_FILE"]).read_text().strip()
    url = os.environ["VAULT_ADDR"].rstrip("/") + "/v1/secret/data/defects/db"
    request = Request(url, headers={"X-Vault-Token": token})
    try:
        with urlopen(request, timeout=5) as response:
            data = json.load(response)["data"]["data"]
        fields = ("host", "port", "dbname", "user", "password")
        if not all(isinstance(data.get(key), str) and data[key] for key in fields):
            raise ValueError
        return {key: data[key] for key in fields} | {"port": int(data["port"])}
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        raise RuntimeError("Не удалось прочитать параметры БД из Vault KV v2") from None
