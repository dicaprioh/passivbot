# fix_ui_checks.ps1
# 안전 주석: 이 스크립트는 변경사항을 커밋한 뒤 검사만 수행합니다.
Set-StrictMode -Version Latest

Write-Host "1) 현재 디렉토:" (Get-Location)

# 1) 안전 백업 커밋 (만약 변경사항이 있으면)
Write-Host "`n==> 1) Git: add & commit (backup)"
git add -A
$commitMsg = "backup before ui fixes - $(Get-Date -Format o)"
# only commit if there are staged changes
$staged = git diff --cached --name-only
if ($staged) {
  git commit -m $commitMsg
} else {
  Write-Host "-> No staged changes to commit."
}

# 2) 긴 파일 경로 허용 (Windows/Git)
Write-Host "`n==> 2) Enable long paths for git (global)"
git config --global core.longpaths true

# 3) (옵션) 탭을 4 스페이스로 바꾸려면 아래 줄의 주석을 해제하세요.
# 주의: 이 작업은 파일의 서식을 변경합니다. 필요시 건너뛰세요.
# Write-Host "`n==> 3) Converting tabs to 4 spaces in .py files (preview)..."
# Get-ChildItem -Path . -Include *.py -Recurse | ForEach-Object {
#   (Get-Content -Raw $_.FullName) -replace "`t", "    " | Set-Content -Encoding utf8 $_.FullName
# }
# Write-Host "-> Tab->space conversion completed."

# 4) Python syntax check for specific UI files
Write-Host "`n==> 4) Running python -m py_compile ui/streamlit_app.py ui/configs_utils.py"
python -m py_compile ui/streamlit_app.py 2>&1 | Tee-Object -FilePath py_compile_streamlit.log
python -m py_compile ui/configs_utils.py 2>&1 | Tee-Object -FilePath py_compile_configs_utils.log

Write-Host "`n==> py_compile outputs saved to: py_compile_streamlit.log, py_compile_configs_utils.log"
Write-Host "Tail of py_compile_streamlit.log:"
Get-Content py_compile_streamlit.log -Tail 80

# 5) (선택) Run Streamlit and capture errors to a logfile (non-blocking approach: start-process)
# This will launch Streamlit in a separate window; to capture logs we redirect stderr/stdout to a file.
Write-Host "`n==> 5) (Optional) Run Streamlit and capture stderr to streamlit_error.log"
$streamlitCmd = "streamlit run ui/streamlit_app.py 2> streamlit_error.log"
Write-Host "To run Streamlit now in foreground, run:"
Write-Host "`t" $streamlitCmd
Write-Host "Or to start in background (detached), run:"
Write-Host "`tStart-Process -NoNewWindow -FilePath 'streamlit' -ArgumentList 'run','ui/streamlit_app.py' -RedirectStandardError 'streamlit_error.log'"

Write-Host "`nDone. If errors were written to the logs, please paste the contents of py_compile_streamlit.log or streamlit_error.log here."