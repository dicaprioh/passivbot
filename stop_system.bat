@echo off
echo ====================================
echo 🛑 PassivBot 시스템 종료 스크립트
echo ====================================

cd /d "c:\Users\dicap\Github\passivbot"

echo.
echo 📊 현재 실행 중인 서비스 확인...
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

echo.
echo 🔍 Python 프로세스 종료 중...

:: 포트별로 프로세스 찾아서 종료
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8007.*LISTENING"') do (
    echo 백테스트 서버 (포트 8007) 종료 중... PID: %%a
    taskkill /F /PID %%a 2>nul
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8008.*LISTENING"') do (
    echo API 서버 (포트 8008) 종료 중... PID: %%a  
    taskkill /F /PID %%a 2>nul
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8509.*LISTENING"') do (
    echo Streamlit UI (포트 8509) 종료 중... PID: %%a
    taskkill /F /PID %%a 2>nul
)

echo.
echo 🧹 추가 정리...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM streamlit.exe 2>nul

echo.
echo ✅ 시스템 종료 완료!
echo.
echo 📊 종료 후 포트 상태:
netstat -ano | findstr "800[0-9]" | findstr "LISTENING"

pause
