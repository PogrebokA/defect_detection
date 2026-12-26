"""Integration test against a running Compose stack. Adds one test record."""
import json
import subprocess
import time
from urllib.request import Request, urlopen
from uuid import uuid4


def api(path, body=None):
    data = json.dumps(body).encode() if body else None
    request = Request("http://127.0.0.1:8000" + path, data,
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=5) as response:
        assert response.status == (201 if body else 200)
        return json.load(response)


def compose(*args):
    return subprocess.check_output(["docker", "compose", *args], encoding="utf-8")


compose("run", "--rm", "--no-deps", "flyway", "validate")
# Check Vault access from the application without printing credentials.
compose("exec", "-T", "api", "python", "-c",
        "from app.vault import database_config; assert database_config()['password']")
name = "demo_" + uuid4().hex[:8]
payload = dict(image_filename="test.jpg", defect_class=name, confidence=0.93)
record = api("/defects/", payload)
assert record["status"] == "new"
assert api(f"/defects/{record['id']}") == record
assert api("/defects/?defect_class=" + name) == [record]
assert {"defect_class": name, "count": 1} in api("/stats/")["by_class"]
for _ in range(20):
    if f"{record['id']},{name}" in compose("logs", "--tail", "100", "listener"):
        print("OK: Flyway, Vault, POST, GET, filter, stats, LISTEN/NOTIFY", record["id"], name)
        break
    time.sleep(0.5)
else:
    raise AssertionError("Listener did not receive the event")
