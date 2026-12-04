# Установка зависимостей и подготовка БД (Windows, PowerShell).
# Использование:  .\setup.ps1
# Предусловие: PostgreSQL запущен на localhost:5432, созданы БД defect_detection
# и пользователь app_user (см. README, раздел "Развёртывание").

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# 1. Виртуальное окружение (если ещё нет)
if (-not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "Создаю venv..."
    py -m venv venv
}

# 2. Зависимости
Write-Host "Устанавливаю зависимости..."
& ".\venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
& ".\venv\Scripts\python.exe" -m pip install -r requirements.txt

# 3. Миграции
Write-Host "Применяю миграции Alembic..."
& ".\venv\Scripts\alembic.exe" upgrade head

Write-Host ""
Write-Host "Готово. Запуск в двух терминалах:" -ForegroundColor Green
Write-Host "  .\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"
Write-Host "  .\venv\Scripts\python.exe listener.py"
