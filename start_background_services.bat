@echo off
REM PassivBot 백그라운드 서비스 매니저 시작 (터미널 창 숨김)

echo PassivBot 백그라운드 서비스 시작 중...

cd /d "%~dp0"

REM 필수 파일 존재 확인
if not exist "background_service_manager.py" (
    echo ❌ background_service_manager.py 파일을 찾을 수 없습니다.
    pause
    exit /b 1
)

if not exist "C:\Users\dicap\anaconda3\python.exe" (
    echo ❌ Python 실행 파일을 찾을 수 없습니다.
    echo    경로: C:\Users\dicap\anaconda3\python.exe
    pause
    exit /b 1
)

REM 기존 프로세스 정리 (조건부)
echo 기존 Python 프로세스 확인 중...
tasklist /FI "IMAGENAME eq python.exe" 2>nul | find /I "python.exe" >nul
if %ERRORLEVEL% equ 0 (
    echo 기존 Python 프로세스를 종료합니다...
    taskkill /F /IM python.exe 2>nul
    timeout /t 2 >nul
)

REM 백그라운드 서비스 매니저 시작 (창 숨김 모드)
echo 백그라운드 서비스 매니저 시작 중...
start /B /MIN "" C:\Users\dicap\anaconda3\python.exe background_service_manager.py

REM 서비스 시작 확인을 위한 대기
echo 서비스 시작 대기 중...
timeout /t 5 >nul

REM 서비스 상태 확인
tasklist /FI "IMAGENAME eq python.exe" 2>nul | find /I "python.exe" >nul
if %ERRORLEVEL% neq 0 (
    echo ❌ 서비스 시작에 실패했습니다.
    echo    background_service_manager.py 실행을 확인해주세요.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo ✅ PassivBot 서비스가 백그라운드에서 시작되었습니다!
echo ===============================================
echo.
echo 🎮 서비스 관리자: http://localhost:8500
echo 🤖 메인 애플리케이션: http://localhost:8501
echo ⚙️ 시스템 설정: http://localhost:8522
echo 💼 투자설정: http://localhost:8523
echo 🎯 심볼관리: http://localhost:8532
echo.
echo 📝 주요 특징:
echo - 터미널 창이 숨겨져서 깔끔한 사용자 경험
echo - 백그라운드에서 자동 서비스 관리
echo - 자동 재시작 및 헬스체크 기능
echo - 로그는 logs/service_manager.log에 저장
echo.
echo 💡 서비스 상태는 service_status.json에서 확인 가능
echo ===============================================

REM 브라우저에서 메인 페이지 자동 열기 (선택사항)
timeout /t 3 >nul
start http://localhost:8501

exit /b 0
