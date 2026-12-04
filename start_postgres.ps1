# Запуск локального кластера PostgreSQL (портативная сборка).
# Нужен потому, что системная служба postgresql-x64-19 повреждена.
# Использование:  .\start_postgres.ps1

$ErrorActionPreference = "Stop"

$root = Join-Path $env:LOCALAPPDATA "opencode-pgsql"
$pgCtl = Join-Path $root "pgsql\bin\pg_ctl.exe"
$dataDir = Join-Path $root "data"
$logFile = Join-Path $root "server.log"

if (-not (Test-Path $pgCtl)) {
    Write-Host "Не найден pg_ctl.exe: $pgCtl" -ForegroundColor Red
    Write-Host "Кластер не установлен. См. раздел README 'Особенности текущей машины'."
    exit 1
}

# Проверяем, не запущен ли уже сервер (pg_ctl status возвращает 0, если запущен)
& $pgCtl -D $dataDir status *> $null
if ($LASTEXITCODE -eq 0) {
    Write-Host "PostgreSQL уже запущен (порт 5432)." -ForegroundColor Yellow
    exit 0
}

# Стартуем сервер в фоне с логом.
# Start-Process отвязывает процесс от текущей консоли, иначе утилита,
# запустившая скрипт, будет ждать завершения postgres.
$args = "-D `"$dataDir`" -l `"$logFile`" -o `"-p 5432 -c listen_addresses=localhost`" start"
Start-Process -FilePath $pgCtl -ArgumentList $args -WindowStyle Hidden | Out-Null

# Ждём, пока сервер начнёт принимать подключения (максимум 30 секунд)
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    & (Join-Path $root "pgsql\bin\pg_isready.exe") -h localhost -p 5432 *> $null
    if ($LASTEXITCODE -eq 0) { $ready = $true; break }
}
if (-not $ready) {
    Write-Host "PostgreSQL не поднялся за 30 секунд. См. лог: $logFile" -ForegroundColor Red
    exit 1
}

Write-Host "PostgreSQL запущен на localhost:5432. Лог: $logFile" -ForegroundColor Green
