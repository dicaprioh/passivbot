# API Keys 보안 가이드

## ⚠️ 중요: API Keys 보안

### 절대 하지 말아야 할 것들
- ❌ API key를 코드에 하드코딩
- ❌ GitHub 등 공개 저장소에 API key 업로드  
- ❌ API key를 스크린샷이나 로그에 노출
- ❌ 불필요한 권한이 있는 API key 사용

### 안전한 API Key 관리 방법

#### 1. 환경 변수 사용
```bash
# Windows PowerShell
$env:OKX_API_KEY="your_real_api_key"
$env:OKX_SECRET="your_real_secret"
$env:OKX_PASSPHRASE="your_real_passphrase"

# Linux/Mac
export OKX_API_KEY="your_real_api_key"
export OKX_SECRET="your_real_secret"
export OKX_PASSPHRASE="your_real_passphrase"
```

#### 2. api-keys.json 파일 수정
```json
{
    "okx_01": {
        "exchange": "okx",
        "key": "your_actual_okx_api_key",
        "secret": "your_actual_okx_secret", 
        "passphrase": "your_actual_okx_passphrase",
        "test": true
    }
}
```

#### 3. OKX API Key 권한 설정
- ✅ **읽기(Read)**: 계좌 잔고, 포지션 조회
- ✅ **거래(Trade)**: 주문 생성/취소 
- ❌ **출금(Withdraw)**: 가능하면 비활성화 권장

#### 4. 테스트 환경 사용
- 처음에는 반드시 `"test": true` 설정
- 테스트넷에서 충분히 검증 후 실거래 전환
- 소액으로 시작하여 점진적으로 확대

#### 5. IP 제한 설정
- OKX 대시보드에서 특정 IP만 허용하도록 설정
- VPN 사용 시 고정 IP 확보 권장

### 보안 체크리스트
- [ ] API key에 최소 권한만 부여
- [ ] 테스트 모드로 먼저 검증
- [ ] IP 제한 설정 완료
- [ ] .gitignore에 api-keys.json 포함 확인
- [ ] 정기적인 API key 교체
- [ ] 모니터링 및 알림 설정

### 사고 발생 시 대응
1. **즉시 API key 비활성화**
2. **새로운 API key 생성**
3. **계좌 상태 점검**
4. **보안 로그 분석**

---
**⚠️ 주의**: 이 파일도 민감한 정보가 포함될 수 있으니 공유 시 주의하세요.
