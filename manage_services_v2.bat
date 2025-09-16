@echo off
setlocal enabledelayedexpansion

:: Set conda environment
set CONDA_ENV=C:\Users\dicap\anaconda3
set PYTHON_EXE=%CONDA_ENV%\python.exe

echo 🚀 Passivbot Service Manager v2.0
echo =====================================

:: Check if Python executable exists
if not exist "%PYTHON_EXE%" (
    echo ❌ Python executable not found: %PYTHON_EXE%
    echo    Please check your Anaconda installation
    pause
    exit /b 1
)

:: Check if Python service manager exists
if not exist "%~dp0service_manager.py" (
    echo ❌ service_manager.py not found in: %~dp0
    pause
    exit /b 1
)

:: Main logic with enhanced service management
if "%1"=="status" goto show_status
if "%1"=="start" goto start_service
if "%1"=="stop" goto stop_service  
if "%1"=="restart" goto restart_service
if "%1"=="cleanup" goto cleanup_services
if "%1"=="all" goto start_all

:: Default action - show menu
:show_menu
echo.
echo 📋 사용 가능한 명령:
echo   status                    - 모든 서비스 상태 확인
echo   start [service]          - 서비스 시작 (중복 방지)
echo   stop [service]           - 서비스 중지  
echo   restart [service]        - 서비스 재시작
echo   cleanup                  - 죽은 프로세스 정리
echo   all                      - 기본 서비스들 시작
echo.
echo 📦 서비스 목록:
echo   api_server              - API 서버
echo   backtest_server         - 백테스트 서버  
echo   streamlit               - Streamlit UI
echo   trading_bot             - 트레이딩 봇
echo.
echo 예시: %0 start backtest_server
echo      %0 restart all
goto end

:show_status
echo 📊 서비스 상태 확인 중...
%PYTHON_EXE% "%~dp0service_manager.py" status
goto end

:start_service
if "%2"=="" (
    echo ❌ 서비스명을 지정해주세요
    echo 사용법: %0 start [service_name]
    goto end
)
echo 🚀 %2 서비스 시작 중... (중복 방지 적용)
%PYTHON_EXE% "%~dp0service_manager.py" start %2 --force
goto end

:stop_service
if "%2"=="" (
    echo ❌ 서비스명을 지정해주세요  
    echo 사용법: %0 stop [service_name]
    goto end
)
echo 🛑 %2 서비스 중지 중...
%PYTHON_EXE% "%~dp0service_manager.py" stop %2
goto end

:restart_service
if "%2"=="" (
    echo ❌ 서비스명을 지정해주세요
    echo 사용법: %0 restart [service_name]  
    goto end
)
echo 🔄 %2 서비스 재시작 중...
%PYTHON_EXE% "%~dp0service_manager.py" restart %2
goto end

:cleanup_services
echo 🧹 죽은 프로세스 정리 중...
%PYTHON_EXE% "%~dp0service_manager.py" cleanup
goto end

:start_all
echo 🚀 기본 서비스들 시작 중... (백테스트 서버 + Streamlit UI)
echo.
echo 1️⃣ 백테스트 서버 시작...
%PYTHON_EXE% "%~dp0service_manager.py" start backtest_server --force
echo.
echo 2️⃣ Streamlit UI 시작...  
%PYTHON_EXE% "%~dp0service_manager.py" start streamlit --force
echo.
echo ✅ 기본 서비스 시작 완료
echo 📊 현재 상태:
%PYTHON_EXE% "%~dp0service_manager.py" status
goto end

:end
echo.
echo 🏁 작업 완료
pause
