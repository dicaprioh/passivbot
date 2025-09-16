# PassivBot 시작 가이드

## 🚀 빠른 시작

### 1. 추천 방법 (운영용)
```batch
start_passivbot.bat
```
**또는** 완전 숨김 모드로 바로 시작:
```batch
start_passivbot_silent.vbs
```

### 2. 개발/디버깅용
```batch
start_background_services.bat
```

### 3. 서비스 중지
```batch
stop_background_services.bat
```

### 4. 상태 확인
```batch
python check_services.py
```

## 📁 파일 구조 (정리 후)

### ✅ 유지된 파일
- `start_passivbot.bat` - **메인 통합 스크립트** (운영/개발 모드 선택)
- `start_passivbot_silent.vbs` - 완전 숨김 모드 (더블클릭 권장)
- `start_background_services.bat` - 백그라운드 서비스 시작
- `stop_background_services.bat` - 모든 서비스 중지
- `background_service_manager.py` - 백그라운드 서비스 매니저
- `check_services.py` - 서비스 상태 확인 도구

### ❌ 정리된 파일 (더 이상 불필요)
- `quick_start.bat` - 기능이 통합됨
- `start_enhanced_system.bat` - 중복 기능
- `start_integrated_system.bat` - 중복 기능  
- `start_system.bat` - 오래된 방식
- `stop_system.bat` - 대체됨
- `start_settings.bat` - 자동화됨
- `start_investment_manager.bat` - 자동화됨
- `start_bot_conda.bat` - 사용하지 않음
- `manage_services.bat` - 기능이 통합됨
- `manage_services_v2.bat` - 기능이 통합됨
- `check_environment.bat` - 불필요

## 🎯 사용 시나리오

### 운영 환경 (일반 사용자)
1. `start_passivbot_silent.vbs` 더블클릭
2. 자동으로 브라우저에서 http://localhost:8501 열림
3. 모든 작업 완료

### 개발 환경 (개발자)
1. `start_passivbot.bat` 실행
2. "2. 백그라운드 모드" 선택
3. 터미널에서 로그 확인 가능

### 문제 해결
1. `python check_services.py` - 상태 확인
2. `stop_background_services.bat` - 모든 서비스 중지
3. 다시 시작

## 🔧 주요 개선사항

### Before (정리 전)
- 배치파일 11개
- 기능 중복 및 혼란
- 어떤 파일을 사용해야 할지 불분명

### After (정리 후)  
- 배치파일 4개 (50% 이상 감소)
- 명확한 역할 분담
- 사용자 친화적 인터페이스
- 운영/개발 모드 구분

## 📊 서비스 포트 매핑
- 🎮 서비스 관리자: 8500
- 🤖 메인 애플리케이션: 8501
- ⚙️ 시스템 설정: 8522  
- 💼 투자설정: 8523
- 🎯 심볼관리: 8532
