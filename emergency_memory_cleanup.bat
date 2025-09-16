@echo off
REM ============================================================
REM 긴급 메모리 정리 및 VS Code OOM 해결 스크립트
REM ============================================================

title 긴급 메모리 정리
color 0C

echo.
echo ====================================================
echo          🚨 긴급 메모리 정리 실행 중...
echo ====================================================
echo.

REM 1. 메모리 상태 확인
echo [1/6] 현재 메모리 상태 확인...
powershell -Command "Get-WmiObject -Class Win32_OperatingSystem | Select-Object @{Name='TotalGB';Expression={[math]::Round($_.TotalVisibleMemorySize/1024/1024, 2)}}, @{Name='FreeGB';Expression={[math]::Round($_.FreePhysicalMemory/1024/1024, 2)}}, @{Name='UsedGB';Expression={[math]::Round(($_.TotalVisibleMemorySize - $_.FreePhysicalMemory)/1024/1024, 2)}} | Format-Table -AutoSize"

REM 2. VS Code 프로세스 메모리 확인
echo [2/6] VS Code 프로세스 메모리 사용량...
powershell -Command "Get-Process Code -ErrorAction SilentlyContinue | Sort-Object WS -Descending | Select-Object -First 3 ProcessName, Id, @{Name='MemoryMB';Expression={[math]::Round($_.WS / 1MB, 1)}} | Format-Table -AutoSize"

REM 3. 임시 파일 정리
echo [3/6] 임시 파일 정리 중...
del /Q /F "%TEMP%\*.*" 2>nul
del /Q /F "%TMP%\*.*" 2>nul
rd /S /Q "%TEMP%\vscode-*" 2>nul
rd /S /Q "%TEMP%\ms-vscode*" 2>nul
echo ✅ 임시 파일 정리 완료

REM 4. VS Code 워크스페이스 캐시 정리
echo [4/6] VS Code 캐시 정리 중...
rd /S /Q "%APPDATA%\Code\CachedData" 2>nul
rd /S /Q "%APPDATA%\Code\logs" 2>nul
rd /S /Q "%APPDATA%\Code\User\workspaceStorage" 2>nul
echo ✅ VS Code 캐시 정리 완료

REM 5. 프로젝트 캐시 정리
echo [5/6] 프로젝트 캐시 정리 중...
rd /S /Q "__pycache__" 2>nul
rd /S /Q ".pytest_cache" 2>nul
rd /S /Q "node_modules\.cache" 2>nul
for /D %%d in (caches\*) do rd /S /Q "%%d" 2>nul
echo ✅ 프로젝트 캐시 정리 완료

REM 6. 시스템 메모리 정리
echo [6/6] 시스템 메모리 정리 중...
powershell -Command "[System.GC]::Collect(); [System.GC]::WaitForPendingFinalizers(); [System.GC]::Collect();"
rundll32.exe advapi32.dll,ProcessIdleTasks
echo ✅ 시스템 메모리 정리 완료

echo.
echo ====================================================
echo           ✅ 긴급 메모리 정리 완료!
echo ====================================================

REM 정리 후 메모리 상태 확인
echo.
echo 📊 정리 후 메모리 상태:
powershell -Command "Get-WmiObject -Class Win32_OperatingSystem | Select-Object @{Name='FreeGB';Expression={[math]::Round($_.FreePhysicalMemory/1024/1024, 2)}}, @{Name='UsagePercent';Expression={[math]::Round((($_.TotalVisibleMemorySize - $_.FreePhysicalMemory)/$_.TotalVisibleMemorySize)*100, 1)}} | Format-Table -AutoSize"

echo.
echo 💡 권장사항:
echo   1. VS Code를 재시작하세요
echo   2. 불필요한 확장 프로그램을 비활성화하세요
echo   3. 큰 파일들은 별도로 열어보세요
echo   4. 정기적으로 이 스크립트를 실행하세요
echo.

pause