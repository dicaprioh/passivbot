@echo off
echo ⚙️ 시스템 설정 UI 시작 중...
echo.

REM 환경 변수 설정
set SKIP_RUST_COMPILE=1
set USE_PURE_PYTHON=1
set PASSIVBOT_DISABLE_RUST=1

REM Python 경로 설정
set PYTHONPATH=%CD%;%CD%\src;%PYTHONPATH%

REM 사용 가능한 포트 찾기 (간단한 설정 UI 우선 시도)
for /l %%p in (8522,1,8530) do (
    netstat -ano | findstr ":%%p" >nul
    if errorlevel 1 (
        echo 🌐 설정 UI를 포트 %%p에서 시작합니다...
        C:\Users\dicap\anaconda3\Scripts\streamlit.exe run ui/simple_settings.py --server.port %%p --server.headless false
        goto :eof
    )
)

echo ❌ 사용 가능한 포트를 찾을 수 없습니다 (8522-8530)
pause
