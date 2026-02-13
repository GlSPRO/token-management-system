<#
Run local development environment without Docker.

This script will:
- create a virtual environment in .venv (if missing)
- activate it
- install required Python packages from requirements.txt
- apply Django migrations
- (optionally) create a superuser interactively
- run the development server on 127.0.0.1:8000

Usage: run in PowerShell from repository root:
    .\scripts\run_local.ps1

Notes:
- By default the project will use SQLite (no Postgres required) if DATABASE_HOST is not set.
- To use a local Postgres, set DATABASE_HOST, DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD environment variables before running.
#>

Set-StrictMode -Version Latest

function Ensure-Venv {
    if (-Not (Test-Path -Path .venv)) {
        Write-Host "Creating virtual environment .venv..."
        python -m venv .venv
    } else {
        Write-Host ".venv already exists"
    }
}

function Activate-Venv {
    $activate = Join-Path -Path (Get-Location) -ChildPath ".venv\Scripts\Activate.ps1"
    if (-Not (Test-Path $activate)) {
        throw "Virtualenv activate script not found: $activate"
    }
    Write-Host "Activating virtual environment..."
    & $activate
}

Write-Host "Setting up local development environment (SQLite by default)"
Ensure-Venv

# Activate the venv in the current shell
Activate-Venv

# Load .env if present (simple KEY=VALUE parser)
$envFile = Join-Path (Get-Location) '.env'
if (Test-Path $envFile) {
    Write-Host "Loading environment variables from .env"
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith('#')) {
            $parts = $line -split('=',2)
            if ($parts.Count -eq 2) {
                $k = $parts[0].Trim()
                $v = $parts[1].Trim()
                if ($k) { Set-Item -Path "Env:$k" -Value $v }
            }
        }
    }
}

Write-Host "Upgrading pip and installing requirements..."
python -m pip install --upgrade pip
if (Test-Path requirements.txt) {
    python -m pip install -r requirements.txt
} else {
    Write-Warning "requirements.txt not found in repository root"
}

Write-Host "Applying migrations..."
python manage.py migrate --noinput

Write-Host "You can create a superuser now (optional). Press Enter to skip or type 'y' to create:"
$choice = Read-Host
if ($choice -eq 'y') {
    python manage.py createsuperuser
}

Write-Host "Starting development server at http://127.0.0.1:8000"
python manage.py runserver 0.0.0.0:8000
