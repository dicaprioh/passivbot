@echo off
chcp 65001 > nul
title PassivBot 시스템 문제 해결 및 자동 복구

echo.
echo ████████████████████████████████████████████████████
echo ██      PassivBot 시스템 문제 해결 센터          ██
echo ████████████████████████████████████████████████████
echo.

:main_menu
echo [1] 🔍 시스템 상태 진단
echo [2] 🚀 모든 서비스 시작
echo [3] 🔄 문제 서비스 자동 복구
echo [4] 🛑 모든 서비스 중지
echo [5] 📊 실시간 모니터링 시작
echo [6] 🧹 시스템 정리 및 최적화
echo [7] 📝 로그 확인
echo [0] 종료
echo.
set /p choice="선택하세요 (0-7): "

if "%choice%"=="1" goto diagnose
if "%choice%"=="2" goto start_all
if "%choice%"=="3" goto auto_recover
if "%choice%"=="4" goto stop_all
if "%choice%"=="5" goto monitor
if "%choice%"=="6" goto cleanup
if "%choice%"=="7" goto logs
if "%choice%"=="0" goto exit
goto main_menu

:diagnose
echo.
echo 🔍 시스템 상태 진단 중...
echo ================================

echo.
echo 📡 포트 사용 현황:
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

echo.
echo 💻 시스템 리소스:
powershell "Get-WmiObject -Class Win32_Processor | Select-Object LoadPercentage | ForEach-Object { 'CPU 사용률: ' + $_.LoadPercentage + '%%' }"
powershell "Get-WmiObject -Class Win32_OperatingSystem | ForEach-Object { 'Memory 사용률: ' + [math]::Round((($_.TotalVisibleMemorySize - $_.FreePhysicalMemory) / $_.TotalVisibleMemorySize) * 100, 1) + '%%' }"

echo.
echo 🔧 Python 프로세스:
tasklist | findstr python.exe

echo.
echo 📊 Streamlit 프로세스:
tasklist | findstr streamlit.exe

echo.
pause
goto main_menu

:start_all
echo.
echo 🚀 모든 서비스 시작 중...
echo ================================

echo API 서버 시작 중...
start /B C:\Users\dicap\anaconda3\python.exe -m uvicorn api.server:app --host 0.0.0.0 --port 8003
timeout 3 > nul

echo 메인 UI 시작 중...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/streamlit_app.py --server.port 8501
timeout 3 > nul

echo 투자설정 관리자 시작 중...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/investment_config_manager.py --server.port 8523
timeout 3 > nul

echo 심볼 관리자 시작 중...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/symbol_manager.py --server.port 8532
timeout 3 > nul

echo 시스템 모니터 시작 중...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/system_monitoring_dashboard.py --server.port 8540
timeout 3 > nul

echo.
echo ✅ 모든 서비스 시작 명령 전송 완료!
echo 📋 서비스 확인:
echo    - 메인 UI: http://localhost:8501
echo    - API 서버: http://localhost:8003
echo    - 투자설정: http://localhost:8523
echo    - 심볼관리: http://localhost:8532
echo    - 시스템모니터: http://localhost:8540
echo.
pause
goto main_menu

:auto_recover
echo.
echo 🔄 문제 서비스 자동 복구 중...
echo ================================

echo 1단계: 문제 프로세스 정리...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul
timeout 3 > nul

echo 2단계: 포트 충돌 해결...
for %%p in (8003 8501 8523 8532 8540) do (
    echo 포트 %%p 정리 중...
    for /f "tokens=5" %%i in ('netstat -ano ^| findstr :%%p ^| findstr LISTENING') do (
        taskkill /F /PID %%i 2>nul
    )
)

timeout 5 > nul

echo 3단계: 핵심 서비스 재시작...
echo API 서버 복구 중...
start /B C:\Users\dicap\anaconda3\python.exe -m uvicorn api.server:app --host 0.0.0.0 --port 8003
timeout 5 > nul

echo 메인 UI 복구 중...
start /B C:\Users\dicap\anaconda3\python.exe -m streamlit run ui/streamlit_app.py --server.port 8501
timeout 5 > nul

echo 4단계: 서비스 상태 확인...
echo 활성 포트 확인:
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

echo.
echo ✅ 자동 복구 완료!
pause
goto main_menu

:stop_all
echo.
echo 🛑 모든 서비스 중지 중...
echo ================================

echo Python 프로세스 종료...
taskkill /F /IM python.exe 2>nul

echo Streamlit 프로세스 종료...
taskkill /F /IM streamlit.exe 2>nul

echo 포트별 프로세스 정리...
for %%p in (8003 8501 8523 8532 8540) do (
    echo 포트 %%p 정리 중...
    for /f "tokens=5" %%i in ('netstat -ano ^| findstr :%%p ^| findstr LISTENING') do (
        taskkill /F /PID %%i 2>nul
    )
)

echo.
echo ✅ 모든 서비스가 중지되었습니다!
pause
goto main_menu

:monitor
echo.
echo 📊 실시간 모니터링 시작...
echo ================================
echo Ctrl+C로 중지할 수 있습니다.
echo.

:monitor_loop
cls
echo 📊 PassivBot 실시간 모니터링 - %date% %time%
echo ================================================================

echo.
echo 🔍 서비스 상태:
for %%p in (8003:API서버 8501:메인UI 8523:투자설정 8532:심볼관리 8540:모니터) do (
    for /f "tokens=1,2 delims=:" %%a in ("%%p") do (
        netstat -ano | findstr :%%a | findstr LISTENING >nul
        if !errorlevel! equ 0 (
            echo ✅ %%b ^(포트 %%a^): 정상 실행 중
        ) else (
            echo ❌ %%b ^(포트 %%a^): 중지됨
        )
    )
)

echo.
echo 💻 시스템 리소스:
powershell "Get-WmiObject -Class Win32_Processor | Select-Object LoadPercentage | ForEach-Object { 'CPU: ' + $_.LoadPercentage + '%%' }"
powershell "Get-WmiObject -Class Win32_OperatingSystem | ForEach-Object { 'Memory: ' + [math]::Round((($_.TotalVisibleMemorySize - $_.FreePhysicalMemory) / $_.TotalVisibleMemorySize) * 100, 1) + '%%' }"

echo.
echo 🔄 10초 후 갱신됩니다... (Ctrl+C로 중지)
timeout 10 > nul
goto monitor_loop

:cleanup
echo.
echo 🧹 시스템 정리 및 최적화 중...
echo ================================

echo 1단계: 임시 파일 정리...
if exist "logs\*.log" (
    echo 오래된 로그 파일 정리...
    forfiles /p logs /m *.log /d -7 /c "cmd /c del @path" 2>nul
)

echo 2단계: 프로세스 정리...
taskkill /F /IM python.exe 2>nul
timeout 2 > nul

echo 3단계: 포트 정리...
for %%p in (8003 8501 8523 8532 8540) do (
    for /f "tokens=5" %%i in ('netstat -ano ^| findstr :%%p ^| findstr LISTENING') do (
        taskkill /F /PID %%i 2>nul
    )
)

echo 4단계: 캐시 정리...
if exist "__pycache__" rmdir /s /q __pycache__ 2>nul
if exist "ui\__pycache__" rmdir /s /q ui\__pycache__ 2>nul

echo.
echo ✅ 시스템 정리 완료!
pause
goto main_menu

:logs
echo.
echo 📝 로그 확인
echo ================================

if exist "logs\system_monitor.log" (
    echo 시스템 모니터 로그 (최근 20줄):
    powershell "Get-Content 'logs\system_monitor.log' | Select-Object -Last 20"
    echo.
)

if exist "logs\incidents.json" (
    echo 인시던트 로그 존재
    echo.
)

if exist "service_status.json" (
    echo 서비스 상태 파일:
    type service_status.json
    echo.
)

pause
goto main_menu

:exit
echo.
echo 👋 PassivBot 시스템 문제 해결 센터를 종료합니다.
echo 문제가 발생하면 언제든 다시 실행하세요!
pause
exit
