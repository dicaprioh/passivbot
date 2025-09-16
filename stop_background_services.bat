@echo off
REM PassivBot 백그라운드 서비스 중지

echo PassivBot 서비스 중지 중...

cd /d "%~dp0"

REM 서비스 매니저 PID 확인 및 종료
if exist service_manager.pid (
    set /p MANAGER_PID=<service_manager.pid
    echo 서비스 매니저 종료 중... (PID: %MANAGER_PID%)
    taskkill /F /PID %MANAGER_PID% 2>nul
    del service_manager.pid 2>nul
)

REM Python/Streamlit 프로세스 모두 종료
echo 관련 프로세스 정리 중...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul

REM 잠시 대기
timeout /t 2 >nul

echo.
echo ===============================================
echo ✅ PassivBot 서비스가 모두 중지되었습니다!
echo ===============================================
echo.
echo 📊 최종 상태:
if exist service_status.json (
    echo - 서비스 상태 파일: service_status.json
    echo - 로그 파일: logs/service_manager.log
) else (
    echo - 모든 서비스가 정상적으로 종료되었습니다
)
echo.
echo 💡 다시 시작하려면: start_background_services.bat
echo ===============================================

pause
exit /b 0
