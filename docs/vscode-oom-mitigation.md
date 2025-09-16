# VS Code OOM Mitigation for this workspace

요약
- 원인: 워크스페이스에 대용량 폴더(`backups`, `historical_data`, `logs`, `notebooks`)가 포함되어 있고, VS Code의 파일 감시/검색/언어 서버가 이를 인덱싱하며 메모리를 과다 사용.
- 조치: `.vscode/settings.json`에 `files.exclude`, `search.exclude`, `files.watcherExclude`를 추가했고, Python language server 부담을 낮추는 설정을 적용함.

빠른 확인
1. VS Code에서 변경된 설정이 적용되었는지 확인:

```powershell
# VS Code를 재시작한 뒤
# settings.json이 올바른지 확인하려면 파일을 열어 아래 키들이 중복 없이 존재하는지 확인하세요:
# files.exclude, search.exclude, files.watcherExclude, python.analysis.typeCheckingMode, python.analysis.indexing
Get-Content .vscode\settings.json
```

권장된 추가 절차
- 사용하지 않는 확장 비활성화:
  - Python 관련 확장(여러 개 설치되어 있다면 Pylance 하나로 통일)
  - Live Share, Docker, Remote-WSL 등 사용하지 않으면 비활성화
- 열려 있는 터미널과 디버거 닫기
- 편집기 탭을 최소화
- 워크스페이스를 필요 단위로 분리(예: `passivbot`는 코드만, 데이터는 별도 폴더로 이동)

모니터링 스크립트
- `tools\monitor-vscode-memory.ps1`를 실행하면 VS Code 프로세스의 메모리 사용을 1분 간격으로 기록합니다.

테스트 방법
1. 변경 전/후 반복 재현: 동일 작업(검색, 전체 프로젝트에서 문자열 찾기, 대규모 파일 열기)을 수행하여 OOM 발생 빈도 비교.
2. VS Code 안정성 확인: 24시간 동안 개발 작업을 평상시대로 수행.

심층 권장(옵션)
- RAM 업그레이드 또는 페이지 파일 증설
- VS Code Insiders로 테스트(버그가 수정된 최신 빌드가 유리할 수 있음)
- 확장 중 의심되는 확장은 한 번에 하나씩 비활성화/활성화하여 원인 추적

문의
- 추가로 자동화된 프로파일링(Heap snapshot)이나 확장 목록 추출을 원하시면 알려주세요.
