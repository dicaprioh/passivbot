#!/usr/bin/env python3
"""
Scan repository for heavy imports (pandas/numpy/matplotlib), duplicated logging.basicConfig, and direct accesses to large data folders.
Usage: python tools/find_heavy_imports_and_logging.py
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEAVY = [r"^\s*import\s+pandas", r"^\s*import\s+numpy", r"^\s*import\s+matplotlib", r"^\s*from\s+matplotlib"]
LOGGING = [r"logging\.basicConfig", r"logging\.FileHandler", r"getLogger\("]
DATA_FOLDERS = [r"historical_data", r"backups", r"logs", r"notebooks"]

results = {
    'heavy_imports': [],
    'logging_calls': [],
    'data_access': []
}

for p in ROOT.rglob('*.py'):
    # skip virtual envs or site-packages
    if 'venv' in p.parts or 'site-packages' in p.parts:
        continue
    text = p.read_text(encoding='utf-8', errors='ignore')
    lines = text.splitlines()
    for i, line in enumerate(lines, start=1):
        for pattern in HEAVY:
            if re.search(pattern, line):
                results['heavy_imports'].append((str(p.relative_to(ROOT)), i, line.strip()))
        for pattern in LOGGING:
            if re.search(pattern, line):
                results['logging_calls'].append((str(p.relative_to(ROOT)), i, line.strip()))
        for df in DATA_FOLDERS:
            if df in line:
                results['data_access'].append((str(p.relative_to(ROOT)), i, line.strip()))

# write simple report
out = ROOT / 'logs' / 'code_analysis_report.txt'
out.parent.mkdir(parents=True, exist_ok=True)
with out.open('w', encoding='utf-8') as f:
    f.write('Heavy imports (pandas/numpy/matplotlib)\n')
    for item in results['heavy_imports']:
        f.write(f"{item[0]}:{item[1]}: {item[2]}\n")
    f.write('\nLogging calls and handlers\n')
    for item in results['logging_calls']:
        f.write(f"{item[0]}:{item[1]}: {item[2]}\n")
    f.write('\nData folder access (historical_data/backups/logs/notebooks)\n')
    for item in results['data_access']:
        f.write(f"{item[0]}:{item[1]}: {item[2]}\n")

print(f"Report written to {out}")

