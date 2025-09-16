@echo off
REM ============================================================
REM PassivBot 시스템 유효성 검증 스크립트
REM ============================================================

title PassivBot 시스템 검증
color 0E

echo.
echo ====================================================
echo         🔍 PassivBot 시스템 유효성 검증
echo ====================================================
echo.

cd /d "%~dp0"

set ERROR_COUNT=0

REM Python 설치 확인
echo [1/6] Python 설치 확인...
if exist "C:\Users\dicap\anaconda3\python.exe" (
    echo ✅ Python 실행 파일 발견: C:\Users\dicap\anaconda3\python.exe
    C:\Users\dicap\anaconda3\python.exe --version 2>nul
    if %ERRORLEVEL% neq 0 (
        echo ❌ Python 실행 테스트 실패
        set /a ERROR_COUNT+=1
    ) else (
        echo ✅ Python 실행 테스트 성공
    )
) else (
    echo ❌ Python 실행 파일을 찾을 수 없습니다
    set /a ERROR_COUNT+=1
)

echo.

REM 필수 Python 스크립트 확인
echo [2/6] 필수 Python 스크립트 확인...
set REQUIRED_FILES=background_service_manager.py service_manager.py check_services.py

for %%f in (%REQUIRED_FILES%) do (
    if exist "%%f" (
        echo ✅ %%f 발견
    ) else (
        echo ❌ %%f 누락
        set /a ERROR_COUNT+=1
    )
)

echo.

REM 배치 파일 확인
echo [3/6] 주요 배치 파일 확인...
set BATCH_FILES=start_passivbot.bat start_background_services.bat stop_background_services.bat manage_services_v2.bat

for %%f in (%BATCH_FILES%) do (
    if exist "%%f" (
        echo ✅ %%f 발견
    ) else (
        echo ❌ %%f 누락
        set /a ERROR_COUNT+=1
    )
)

echo.

REM VBS 스크립트 확인
echo [4/6] VBS 스크립트 확인...
if exist "start_passivbot_silent.vbs" (
    echo ✅ start_passivbot_silent.vbs 발견
) else (
    echo ❌ start_passivbot_silent.vbs 누락
    set /a ERROR_COUNT+=1
)

echo.

REM 디렉토리 구조 확인
echo [5/6] 디렉토리 구조 확인...
set REQUIRED_DIRS=logs configs api src

for %%d in (%REQUIRED_DIRS%) do (
    if exist "%%d\" (
        echo ✅ %%d 디렉토리 발견
    ) else (
        echo ⚠️  %%d 디렉토리 누락 (자동 생성될 예정)
        mkdir "%%d" 2>nul
    )
)

echo.

REM 포트 사용 가능성 확인
echo [6/6] 주요 포트 사용 가능성 확인...
set PORTS=8500 8501 8522 8523 8532

for %%p in (%PORTS%) do (
    netstat -an | find ":%%p " >nul 2>&1
    if %ERRORLEVEL% equ 0 (
        echo ⚠️  포트 %%p 이미 사용 중
    ) else (
        echo ✅ 포트 %%p 사용 가능
    )
)

echo.
echo ====================================================
echo                  🎯 검증 결과
echo ====================================================

if %ERROR_COUNT% equ 0 (
    echo ✅ 모든 검증 통과! 시스템이 정상적으로 구성되었습니다.
    echo.
    echo 🚀 PassivBot을 시작할 준비가 완료되었습니다.
    echo    실행 명령: start_passivbot.bat
) else (
    echo ❌ %ERROR_COUNT%개의 문제가 발견되었습니다.
    echo.
    echo 🔧 문제 해결 후 다시 검증을 실행해주세요.
)

echo ====================================================
echo.
pause