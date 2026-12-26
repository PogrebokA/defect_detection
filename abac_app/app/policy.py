from dataclasses import dataclass


@dataclass(frozen=True)
class Employee:
    name: str
    role: str
    shop: int
    clearance: int
    shift: str


@dataclass(frozen=True)
class Defect:
    title: str
    shop: int
    severity: int


EMPLOYEES = {
    "anna": Employee("Анна Соколова", "Оператор", 1, 1, "День"),
    "ivan": Employee("Иван Волков", "Оператор", 2, 1, "День"),
    "oleg": Employee("Олег Морозов", "Инженер ОТК", 1, 2, "День"),
    "vera": Employee("Вера Орлова", "Инженер ОТК", 2, 3, "Ночь"),
    "lev": Employee("Лев Громов", "Начальник отдела", 1, 3, "День"),
}

DEFECTS = {
    "D-101": Defect("Царапина", 1, 1),
    "D-102": Defect("Вмятина", 1, 2),
    "D-103": Defect("Трещина", 1, 3),
    "D-204": Defect("Скол", 2, 1),
    "D-205": Defect("Расслоение", 2, 3),
}

ACTIONS = {
    "read": "Просмотр",
    "register": "Регистрация",
    "review": "Проверка",
    "approve": "Утверждение",
}
PERMISSIONS = {
    "Оператор": {"read", "register"},
    "Инженер ОТК": {"read", "review"},
    "Начальник отдела": {"read", "approve"},
}


def evaluate(person: Employee, defect: Defect, action: str, shift: str) -> list[dict]:
    """Доступ возможен только при выполнении всех условий."""
    return [
        {"rule": "Полномочия", "ok": action in PERMISSIONS.get(person.role, set()),
         "detail": f"{person.role} · {ACTIONS.get(action, 'Неизвестное действие')}"},
        {"rule": "Цех", "ok": person.shop == defect.shop,
         "detail": f"Цех сотрудника №{person.shop} · цех изделия №{defect.shop}"},
        {"rule": "Допуск", "ok": person.clearance >= defect.severity,
         "detail": f"Уровень {person.clearance} · требуется {defect.severity}"},
        {"rule": "Смена", "ok": person.shift == shift,
         "detail": f"По графику — {person.shift.lower()}, сейчас — {shift.lower()}"},
    ]
