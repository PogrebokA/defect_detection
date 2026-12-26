from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

from .policy import ACTIONS, DEFECTS, EMPLOYEES, evaluate

app = FastAPI(title="Контроль доступа · ABAC")
history = deque(maxlen=50)
# Текст заключения доступен только при разрешённом чтении карты.
REPORTS = {
    "D-101": "Продольная царапина 12 мм. Проверить направляющие линии.",
    "D-102": "Вмятина глубиной 0,7 мм. Требуется повторный замер.",
    "D-103": "Трещина у кромки. Партию направить на дополнительный контроль.",
    "D-204": "Скол на торце. Проверить качество реза.",
    "D-205": "Расслоение в зоне проката. Требуется ультразвуковой контроль.",
}


class Check(BaseModel):
    model_config = ConfigDict(extra="forbid")
    employee: str
    defect: str
    action: str
    shift: Literal["День", "Ночь"]


@app.get("/api/catalog")
async def catalog():
    return {"people": EMPLOYEES, "defects": DEFECTS, "actions": ACTIONS}


@app.get("/api/history")
async def journal():
    return list(history)


@app.post("/api/check")
async def check(request: Check, response: Response):
    person = EMPLOYEES.get(request.employee)
    defect = DEFECTS.get(request.defect)
    if not person or not defect or request.action not in ACTIONS:
        raise HTTPException(400, "Неизвестный сотрудник, объект или действие")
    checks = evaluate(person, defect, request.action, request.shift)
    result = {
        **request.model_dump(),
        "time": datetime.now(timezone.utc).isoformat(),
        "allowed": all(item["ok"] for item in checks),
        "checks": checks,
    }
    history.appendleft(result)
    if not result["allowed"]:
        response.status_code = 403
    elif request.action == "read":
        return result | {"report": REPORTS[request.defect]}
    return result


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))
