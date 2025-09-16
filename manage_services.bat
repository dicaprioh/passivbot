@echo off
echo ======================================
echo    Passivbot 서비스 관리 도구
echo ======================================

cd /d "C:\Users\dicap\Github\passivbot"

:menu
echo.
echo 1. 서비스 상태 확인
echo 2. API 서버만 시작
echo 3. Streamlit만 시작  
echo 4. 모든 서비스 재시작
echo 5. 종료
echo.
set /p choice="선택하세요 (1-5): "

if "%choice%"=="1" goto status
if "%choice%"=="2" goto start_api
if "%choice%"=="3" goto start_streamlit
if "%choice%"=="4" goto restart_all
if "%choice%"=="5" goto end
goto menu

:status
echo.
echo 📊 서비스 상태 확인 중...
C:\Users\dicap\anaconda3\python.exe manage_services.py status
pause
goto menu

:start_api
echo.
echo 🚀 API 서버 시작 중...
C:\Users\dicap\anaconda3\python.exe manage_services.py start-api
pause
goto menu

:start_streamlit
echo.
echo 🖥️ Streamlit 시작 중...
C:\Users\dicap\anaconda3\python.exe manage_services.py start-streamlit
pause
goto menu

:restart_all
echo.
echo 🔄 모든 서비스 재시작 중...
C:\Users\dicap\anaconda3\python.exe manage_services.py restart
pause
goto menu

:end
echo.
echo 👋 관리 도구를 종료합니다.
pause
