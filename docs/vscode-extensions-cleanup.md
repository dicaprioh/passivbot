VS Code 확장 및 프로세스 정리 가이드

목표: VS Code가 OOM에 도달하는 주요 원인(확장, 열려 있는 터미널/디버깅 세션, 인덱싱)을 차단합니다.

1) 현재 설치된 확장 목록 확인
- VS Code 명령 팔레트에서 `Extensions: Show Installed Extensions` 사용 또는 PowerShell에서:

```powershell
code --list-extensions
```

2) 비활성화 권장 확장 (일반적으로 메모리/프로세스 사용이 높은 확장)
- Live Share / Live Server
- Remote - WSL / Remote - SSH (원격 세션이 많다면 끄세요)
- Docker (사용 중이 아니라면)
- GitLens (활성화되어 있으면 편의성 대비 메모리 사용이 큽니다)
- Pylance / Python 중복 설치(하나만 사용)

3) 확장 비활성화 방법
- 확장 사이드바에서 우클릭 -> Disable (Workspace) 선택
- 또는 PowerShell에서(전역 비활성화는 uninstalls):

```powershell
# 확장 비활성화 예시
# code --uninstall-extension eamodio.gitlens
```

4) 열려있는 터미널/디버거 정리
- 터미널 탭에서 불필요한 세션을 닫음
- 디버거에서 중단점/런 세션 종료

5) 프로세스 진단
- PowerShell에서 VS Code 프로세스 메모리 확인:

```powershell
Get-Process -Name Code | Sort-Object -Property WorkingSet -Descending | Select-Object Id,ProcessName,@{n='WorkingSetMB';e={[math]::Round($_.WorkingSet/1MB,2)}},@{n='PrivateMB';e={[math]::Round($_.PrivateMemorySize/1MB,2)}}
```

- 문제를 일으키는 확장이 프로세스별로 분리되어 있다면(일부 확장은 별도 프로세스로 실행됨) 해당 확장만 비활성화 후 재시작하여 비교합니다.

6) 복원 및 테스트
- 변경 후 VS Code 재시작
- 동일 작업(대규모 검색, 노트북 열기 등) 재현하여 OOM 재발 여부 확인

7) 추가 팁
- 편집기에서 열린 탭을 제한
- Auto Save 끄거나 빈번한 저장 작업이 많으면 저장 빈도 낮추기
- 필요한 경우 VS Code를 `--disable-extensions`로 실행하여 확장 영향 확인

```powershell
code --disable-extensions
```

끝.
