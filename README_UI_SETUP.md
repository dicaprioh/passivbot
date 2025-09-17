# UI 개발/실행 가이드 (Windows PowerShell)

다음은 로컬에서 Streamlit UI와 테스트를 실행하기 위한 최소 준비 순서입니다.

1) Python 설치 확인

```powershell
py -3 --version
```

2) 프로젝트 루트에서 가상환경 생성 및 활성화

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3) 개발 의존성 설치

```powershell
pip install -r requirements-dev.txt
```

4) 테스트 실행

```powershell
pytest -q
```

5) Streamlit 앱 실행

```powershell
streamlit run ui/streamlit_app.py
```

문제가 발생하면 터미널 출력을 복사해 이슈로 공유해 주세요. 제가 로그를 보고 더 구체적으로 도와드리겠습니다.
