# Conda로 Python 3.11 환경 생성 및 설치 (한국어 안내)

이 스크립트는 Windows PowerShell 환경에서 빠르게 Python 3.11 전용 conda 환경을 만들고, numpy/pandas 같은 무거운 패키지를 conda로 설치한 뒤 `requirements.txt`를 pip로 설치해주는 자동화 스크립트입니다.

파일 위치: `tools/create_conda_py311_env.ps1`

사용 방법

1. PowerShell을 관리자 권한 없이 열고 리포지토리 루트로 이동합니다.

```powershell
cd C:\Users\<you>\Github\passivbot
```

2. 스크립트 실행 (기본 env 이름: `passivbot-py311`)

```powershell
# 실행 권한이 필요하면 다음을 먼저 실행:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 스크립트 실행
.\tools\create_conda_py311_env.ps1
```

3. 스크립트가 하는 일
- `conda` 명령 존재 확인
- `conda create -n passivbot-py311 python=3.11`
- `numpy==1.22.4`, `pandas==1.5.3`를 `conda-forge`에서 설치
- `pip`, `setuptools`, `wheel` 업그레이드
- `requirements.txt`가 있으면 pip로 추가 설치
- 환경 내부에서 numpy/pandas import smoke test 실행

문제 해결 팁
- `conda` 명령을 찾을 수 없다는 메시지가 나오면 Anaconda/Miniconda가 설치되어 있는지, 그리고 `conda init powershell`을 실행해 PowerShell에서 conda를 사용할 수 있도록 설정했는지 확인하세요.
- 스크립트가 실패하면 에러 출력을 복사해서 알려주시면 원인 진단을 도와드리겠습니다.

권장
- Python 3.13은 일부 패키지에서 바이너리 휠 지원이 부족해 빌드 오류가 발생할 수 있습니다. 3.11 환경을 사용하면 대부분의 과학/데이터 패키지에서 사전 빌드된 바이너리를 사용할 수 있어 안정적입니다.

문의
- 스크립트를 실행해보고 나온 전체 에러 로그를 붙여넣어 주세요. 제가 추가로 분석하고 필요한 수정을 제안하겠습니다.
