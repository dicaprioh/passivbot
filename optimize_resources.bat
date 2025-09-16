@echo off
REM ============================================================
REM PassivBot 리소스 최적화 스크립트
REM ============================================================

title PassivBot 리소스 최적화
color 0B

echo.
echo ====================================================
echo          ⚡ PassivBot 리소스 최적화 시스템
echo ====================================================
echo.

cd /d "%~dp0"

REM Python 경로 확인
set PYTHON_PATH=C:\Users\dicap\anaconda3\python.exe
if not exist "%PYTHON_PATH%" (
    echo ❌ Python이 설치되지 않았거나 경로를 찾을 수 없습니다.
    echo    경로: %PYTHON_PATH%
    pause
    exit /b 1
)

echo ✅ Python 확인: %PYTHON_PATH%
echo.

REM 로그 디렉토리 생성
if not exist "logs" mkdir logs

REM 현재 시스템 상태 확인
echo 🔍 시스템 상태 확인 중...
echo.

REM 메모리 사용량 확인
echo [메모리 정보]
wmic OS get TotalVisibleMemorySize,FreePhysicalMemory /format:list | findstr "="

echo.

REM 프로세스 확인
echo [Python 프로세스]
tasklist /FI "IMAGENAME eq python.exe" /FO TABLE

echo.

REM 최적화 실행
echo 🔧 시스템 최적화 실행 중...
echo.

REM 1. 임시 파일 정리
echo [1/4] 임시 파일 정리...
if exist "%TEMP%\*.tmp" del /Q "%TEMP%\*.tmp" 2>nul
if exist "*.tmp" del /Q "*.tmp" 2>nul
if exist "__pycache__" rmdir /S /Q "__pycache__" 2>nul
echo ✅ 임시 파일 정리 완료

REM 2. 로그 파일 정리 (7일 이상)
echo [2/4] 오래된 로그 파일 정리...
forfiles /P logs /M *.log /D -7 /C "cmd /c del @path" 2>nul
echo ✅ 로그 파일 정리 완료

REM 3. 캐시 정리
echo [3/4] 캐시 정리...
if exist "caches" (
    for /D %%d in (caches\*) do (
        forfiles /P "%%d" /M *.* /D -1 /C "cmd /c del @path" 2>nul
    )
)
echo ✅ 캐시 정리 완료

REM 4. 메모리 최적화 (Python 스크립트 실행)
echo [4/4] 메모리 최적화...
"%PYTHON_PATH%" -c "import gc, sys; collected = gc.collect(); print(f'가비지 컬렉션: {collected}개 객체 정리'); sys.exit(0)" 2>nul
if %ERRORLEVEL% equ 0 (
    echo ✅ 메모리 최적화 완료
) else (
    echo ⚠️ 메모리 최적화 부분적 완료
)

echo.
echo ====================================================
echo                🎉 최적화 완료!
echo ====================================================

REM 최적화 후 상태 확인
echo.
echo 📊 최적화 후 시스템 상태:
echo.

REM 메모리 사용량 재확인
wmic OS get FreePhysicalMemory /format:list | findstr "FreePhysicalMemory"

REM Python 프로세스 재확인
set PYTHON_PROCESSES=0
for /f %%i in ('tasklist /FI "IMAGENAME eq python.exe" /FO CSV ^| find /C "python.exe"') do set PYTHON_PROCESSES=%%i
echo Python 프로세스 수: %PYTHON_PROCESSES%

echo.
echo 💡 최적화 권장사항:
echo   - 정기적으로 이 스크립트를 실행하세요 (일주일에 1-2회)
echo   - 메모리 사용량이 80%% 이상일 때 실행하세요
echo   - 장시간 실행 후 성능 저하 시 실행하세요
echo.
echo 🔗 관련 스크립트:
echo   - validate_system.bat : 시스템 유효성 검증
echo   - start_passivbot.bat  : PassivBot 시작
echo   - stop_system.bat      : 시스템 중지
echo ====================================================

pause