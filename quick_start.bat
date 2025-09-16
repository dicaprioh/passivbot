@echo off
echo ======================================
echo      Passivbot 빠른 시작
echo ======================================

cd /d "%~dp0"

echo 1. API 서버 시작...
start "API Server" cmd /c "C:\Users\dicap\anaconda3\python.exe -m uvicorn api.server:app --host 127.0.0.1 --port 8002"

echo API 서버 시작 중... (5초 대기)
timeout /t 5 /nobreak >nul

echo.
echo 2. 브라우저에서 상태 확인...
start http://127.0.0.1:8002/status

echo.
echo 3. 봇 시작 준비 완료!
echo.
echo 다음 단계:
echo - 브라우저에서 API 상태 확인
echo - API key가 유효한지 확인
echo - 봇 시작: POST http://127.0.0.1:8002/start
echo.
echo ======================================
pause
