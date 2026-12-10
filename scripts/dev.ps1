# Contextly tasks for Windows PowerShell (same targets as the Makefile).
# Usage: ./scripts/dev.ps1 setup | dev | db | db-stop | test | lint | format | content-check | content-import | e2e
param([Parameter(Position = 0)][string]$Target = "dev")

# Native tools write progress to stderr; rely on exit codes instead of PowerShell errors.
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot

function Invoke-In([string]$Dir, [scriptblock]$Block) {
    Push-Location (Join-Path $Root $Dir)
    try { & $Block; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } } finally { Pop-Location }
}

switch ($Target) {
    "setup" {
        python (Join-Path $Root "scripts/generate_secrets.py")
        Invoke-In "backend" { uv sync }
        Invoke-In "frontend" { pnpm install }
    }
    "dev"            { python (Join-Path $Root "scripts/dev.py") }
    "db"             { python (Join-Path $Root "scripts/local_postgres.py") start }
    "db-stop"        { python (Join-Path $Root "scripts/local_postgres.py") stop }
    "test" {
        Invoke-In "backend" { uv run pytest }
        Invoke-In "frontend" { pnpm test }
    }
    "lint" {
        Invoke-In "backend" { uv run ruff check .; uv run ruff format --check .; uv run mypy app }
        Invoke-In "frontend" { pnpm check }
    }
    "format"         { Invoke-In "backend" { uv run ruff check --fix .; uv run ruff format . } }
    "content-check"  { Invoke-In "backend" { uv run contextly content check } }
    "content-import" { Invoke-In "backend" { uv run contextly content import } }
    "e2e"            { Invoke-In "frontend" { pnpm test:e2e } }
    default          { Write-Error "Unknown target: $Target" }
}
