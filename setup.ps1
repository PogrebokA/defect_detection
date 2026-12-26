$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function New-LabSecret {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return [BitConverter]::ToString($bytes).Replace('-', '')
}

if (-not (Test-Path .env)) {
    @("DB_PASSWORD=$(New-LabSecret)", "VAULT_DEV_TOKEN=$(New-LabSecret)") |
        Set-Content -Encoding ascii .env
}
docker compose up -d --build
if ($LASTEXITCODE) { throw 'Check docker compose logs' }
for ($i = 0; $i -lt 60; $i++) {
    try {
        $null = Invoke-RestMethod http://127.0.0.1:8000/stats/ -TimeoutSec 2
        Write-Host 'API ready: http://127.0.0.1:8000/docs'
        return
    } catch { Start-Sleep 2 }
}
throw 'API unavailable. Check docker compose logs api'
