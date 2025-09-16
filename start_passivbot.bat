@echo off
REM ============================================================
REM PassivBot 통합 시작 스크립트 (운영/개발 모드 지원)
REM ============================================================

title PassivBot 시작 관리자
color 0A

echo.
echo ====================================================
echo          🤖 PassivBot 통합 시작 시스템
echo ====================================================
echo.

cd /d "%~dp0"

REM 필수 파일 존재 확인
if not exist "start_passivbot_silent.vbs" (
    echo ❌ start_passivbot_silent.vbs 파일을 찾을 수 없습니다.
    pause
    exit /b 1
)

if not exist "start_background_services.bat" (
    echo ❌ start_background_services.bat 파일을 찾을 수 없습니다.
    pause
    exit /b 1
)

if not exist "C:\Users\dicap\anaconda3\python.exe" (
    echo ❌ Python 실행 파일을 찾을 수 없습니다.
    echo    경로: C:\Users\dicap\anaconda3\python.exe
    pause
    exit /b 1
)

:MENU
REM 실행 모드 선택
echo 실행 모드를 선택하세요:
echo.
echo [1] 🔇 완전 숨김 모드 (운영용 - 권장)
echo [2] 🖥️  백그라운드 모드 (개발용)
echo [3] 📊 상태 확인만
echo [4] 🛑 모든 서비스 중지
echo.
set /p MODE="선택 (1-4): "

if "%MODE%"=="1" goto SILENT_MODE
if "%MODE%"=="2" goto BACKGROUND_MODE  
if "%MODE%"=="3" goto STATUS_CHECK
if "%MODE%"=="4" goto STOP_SERVICES
goto INVALID_CHOICE

:SILENT_MODE
echo.
echo 🔇 완전 숨김 모드로 시작 중...
echo    - 터미널 창이 표시되지 않습니다
echo    - 5초 후 브라우저가 자동으로 열립니다
echo    - 백그라운드에서 모든 서비스가 실행됩니다
echo.
start "" "start_passivbot_silent.vbs"
if %ERRORLEVEL% neq 0 (
    echo ❌ VBS 스크립트 실행에 실패했습니다.
    pause
    goto MENU
)
echo ✅ PassivBot이 백그라운드에서 시작되었습니다!
echo 🌐 메인 페이지: http://localhost:8501
timeout /t 3 >nul
goto END

:BACKGROUND_MODE
echo.
echo 🖥️ 백그라운드 모드로 시작 중...
echo    - 최소한의 터미널 출력
echo    - 개발 및 디버깅에 적합
echo.
call start_background_services.bat
if %ERRORLEVEL% neq 0 (
    echo ❌ 백그라운드 서비스 시작에 실패했습니다.
    pause
    goto MENU
)
goto END

:STATUS_CHECK
echo.
echo 📊 현재 서비스 상태 확인 중...
echo.
if exist "C:\Users\dicap\anaconda3\python.exe" (
    C:\Users\dicap\anaconda3\python.exe check_services.py
) else (
    echo ❌ Python이 설치되지 않았거나 경로를 찾을 수 없습니다.
)
echo.
pause
goto MENU

:STOP_SERVICES
echo.
echo 🛑 모든 서비스 중지 중...
call stop_background_services.bat
goto END

:INVALID_CHOICE
echo.
echo ❌ 잘못된 선택입니다. 다시 선택해주세요.
timeout /t 2 >nul
goto MENU

:MENU
cls
goto :EOF

:END
echo.
echo ====================================================
echo              🎉 작업이 완료되었습니다!
echo ====================================================
echo.
echo 🔗 주요 링크:
echo    🎮 서비스 관리자: http://localhost:8500
echo    🤖 메인 애플리케이션: http://localhost:8501  
echo    ⚙️ 시스템 설정: http://localhost:8522
echo    💼 투자설정: http://localhost:8523
echo    🎯 심볼관리: http://localhost:8532
echo.
echo 💡 상태 확인: python check_services.py
echo 🛑 서비스 중지: stop_background_services.bat
echo ====================================================
timeout /t 5 >nul
