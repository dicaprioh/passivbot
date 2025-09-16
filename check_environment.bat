@echo off
echo ======================================
echo   Passivbot 리부팅 후 환경 확인
echo ======================================

echo.
echo 1. Python 3.12 제거 확인...
where python 2>nul
if %errorlevel%==0 (
    echo 시스템 Python 발견: 
    python --version
) else (
    echo ✅ 시스템 Python 없음 (정상)
)

echo.
echo 2. Conda Python 3.13 확인...
if exist "C:\Users\dicap\anaconda3\python.exe" (
    echo ✅ Conda Python 발견
    C:\Users\dicap\anaconda3\python.exe --version
    C:\Users\dicap\anaconda3\python.exe -c "import ccxt; print(f'ccxt version: {ccxt.__version__}')" 2>nul
    if %errorlevel%==0 (
        echo ✅ ccxt 패키지 정상
    ) else (
        echo ❌ ccxt 패키지 누락
    )
) else (
    echo ❌ Conda Python 없음
)

echo.
echo 3. API Key 설정 확인...
if exist "api-keys.json" (
    echo ✅ API key 파일 존재
) else (
    echo ❌ API key 파일 없음
)

echo.
echo 4. 프로젝트 구조 확인...
if exist "src\main.py" (
    echo ✅ 메인 소스 파일 존재
) else (
    echo ❌ 메인 소스 파일 없음
)

echo.
echo ======================================
echo   환경 확인 완료
echo ======================================
pause
