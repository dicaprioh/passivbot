param(
    [string]$envName = "passivbot-py311",
    [string]$pythonVersion = "3.11"
)

Write-Host "== Creating conda env: $envName (Python $pythonVersion) ==`n"

# Ensure conda is available
try {
    & conda --version > $null 2>&1
} catch {
    Write-Host "conda not found in PATH. Please install Anaconda/Miniconda or run 'conda init powershell' and restart shell." -ForegroundColor Red
    exit 1
}

# Create the environment
Write-Host "Creating environment (may take a few minutes)..."
conda create -n $envName python=$pythonVersion -y
if ($LASTEXITCODE -ne 0) { Write-Host "conda create failed" -ForegroundColor Red; exit 1 }

# Activate environment robustly for PowerShell
$hook = & conda 'shell.powershell' 'hook' 2>$null
if ($LASTEXITCODE -eq 0 -and $hook) {
    Invoke-Expression $hook
    conda activate $envName
} else {
    Write-Host "Could not run conda shell hook. Try: conda init powershell; restart shell; then run this script again." -ForegroundColor Yellow
    Write-Host "Attempting 'conda activate $envName' as fallback..."
    conda activate $envName
}
if ($LASTEXITCODE -ne 0) { Write-Host "Failed to activate env $envName" -ForegroundColor Red; exit 1 }

Write-Host "Installing core packages with conda (numpy, pandas)..."
# Install prebuilt heavy packages to avoid building from source
conda install -n $envName -y -c conda-forge numpy=1.22.4 pandas=1.5.3
if ($LASTEXITCODE -ne 0) { Write-Host "conda install failed" -ForegroundColor Red; exit 1 }

Write-Host "Upgrading pip, setuptools, wheel inside env..."
conda run -n $envName python -m pip install --upgrade pip setuptools wheel
if ($LASTEXITCODE -ne 0) { Write-Host "pip upgrade failed" -ForegroundColor Yellow }

# Install other requirements using pip (will skip/reuse conda packages)
if (Test-Path "requirements.txt") {
    Write-Host "Installing Python requirements via pip (may build some packages if wheels not available)..."
    conda run -n $envName python -m pip install -r "requirements.txt"
    if ($LASTEXITCODE -ne 0) { Write-Host "pip install -r requirements.txt completed with errors" -ForegroundColor Yellow }
} else {
    Write-Host "requirements.txt not found in repository root; skipping pip install." -ForegroundColor Yellow
}

Write-Host "\n== Running smoke test inside environment: import numpy, pandas and print versions =="
conda run -n $envName python - <<'PY'
import sys
print('PYTHON:', sys.executable)
try:
    import numpy as np, pandas as pd
    print('numpy', np.__version__, 'pandas', pd.__version__)
except Exception as e:
    print('Import error:', e)
    raise
print('\nFirst sys.path entries:')
print('\n'.join(sys.path[:5]))
PY

Write-Host "\nDone. If the smoke test succeeded, the environment is ready." -ForegroundColor Green
Write-Host "To enter the environment interactively, run: conda activate $envName"
