@echo off
echo ====================================
echo 투자설정 관리 시스템 시작
echo Investment Configuration Manager
echo ====================================

REM 현재 디렉토리 확인
echo 현재 위치: %CD%

REM Python과 Streamlit 확인
echo Python 경로 확인 중...
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Python을 찾을 수 없습니다. Anaconda 경로로 시도합니다...
    set PYTHON_CMD=C:\Users\dicap\anaconda3\python.exe
) else (
    set PYTHON_CMD=python
)

echo Streamlit 설치 확인 중...
%PYTHON_CMD% -c "import streamlit" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Streamlit이 설치되지 않았습니다. 설치 중...
    %PYTHON_CMD% -m pip install streamlit
)

REM 필요한 폴더 생성
echo 설정 폴더 확인 중...
if not exist "configs" mkdir configs
if not exist "configs\backups" mkdir configs\backups

REM 포트 확인 및 정리
echo 포트 8523 확인 중...
netstat -ano | findstr ":8523" | findstr "LISTENING" >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo 포트 8523이 이미 사용 중입니다. 기존 프로세스를 종료합니다...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8523" ^| findstr "LISTENING"') do (
        echo PID %%a 종료 중...
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 2 >nul
)

echo.
echo ====================================
echo 🚀 투자설정 관리 시스템 시작 중...
echo 📍 URL: http://localhost:8523
echo 🔄 자동으로 브라우저가 열립니다...
echo ====================================
echo.

REM Streamlit 실행
%PYTHON_CMD% -m streamlit run ui\investment_config_manager.py --server.port 8523 --server.headless false

REM 오류 처리
if %ERRORLEVEL% neq 0 (
    echo.
    echo ❌ 투자설정 관리 시스템 시작 실패!
    echo 오류 코드: %ERRORLEVEL%
    echo.
    echo 문제 해결 방법:
    echo 1. Python이 올바르게 설치되어 있는지 확인
    echo 2. Streamlit이 설치되어 있는지 확인: pip install streamlit
    echo 3. 포트 8523이 다른 프로세스에서 사용 중인지 확인
    echo.
    pause
) else (
    echo.
    echo ✅ 투자설정 관리 시스템이 종료되었습니다.
    echo.
)

pause
