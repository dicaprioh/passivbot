# 🔄 리부팅 후 Passivbot 재시작 가이드

## ✅ 리부팅 후 해야 할 일들

### 1단계: 환경 확인
```bash
# 프로젝트 폴더로 이동
cd C:\Users\dicap\Github\passivbot

# 환경 확인 스크립트 실행
check_environment.bat
```

### 2단계: 빠른 시작
```bash
# 빠른 시작 스크립트 실행
quick_start.bat
```

### 3단계: 수동 확인 (필요시)

**Python 환경:**
- ✅ Python 3.12 완전 제거됨
- ✅ Conda Python 3.13만 사용
- ✅ ccxt 4.4.99 설치됨

**파일 상태:**
- ✅ `api-keys.json` - API key 설정
- ✅ `api/server.py` - 수정된 서버 (conda 직접 사용)
- ✅ `src/passivbot.py` - fallback 시스템 적용
- ✅ `src/procedures.py` - ccxt 버전 호환성

**서비스:**
- ✅ API 서버: http://127.0.0.1:8002
- ✅ 상태 확인: GET /status
- ✅ 봇 시작: POST /start

## 🐛 문제가 있다면

### 여전히 Python 3.12 경로가 나타난다면:
1. 환경변수 PATH 수동 정리
2. 레지스트리 정리 (regedit)
3. VSCode Python 인터프리터 재설정

### API Key 오류가 계속 발생한다면:
1. OKX에서 새로운 API key 생성
2. `api-keys.json` 업데이트
3. IP 제한 설정 확인

### 봇이 시작되지 않는다면:
1. 로그 확인: `logs/bot_stderr_stdout.log`
2. 패키지 설치: `C:\Users\dicap\anaconda3\Scripts\pip.exe install ccxt==4.4.99`
3. 설정 파일 확인: `ui/uploaded_config.json`

## 🎯 성공 지표

리부팅 후 시스템이 정상 작동한다면:
- ✅ 로그에 Python 3.12 경로 없음
- ✅ ccxt 버전 충돌 해결
- ✅ 봇이 conda Python으로 시작
- ✅ API key 인증만 남은 문제

---
**최종 목표: 봇이 conda Python 3.13 환경에서 안정적으로 실행되는 것**
