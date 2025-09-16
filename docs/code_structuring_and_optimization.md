코드 구조화 & 최적화 보고서 (초안)

요약 (빠른 관찰)
- 빈번한 heavy imports: `pandas`, `numpy`, `matplotlib`가 많은 파일에 직접 import되어 있음. 모든 파일이 데이터를 즉시 로드하거나 시각화하는 것은 아님.
- 로깅 설정 중복: 여러 모듈에서 `logging.basicConfig`나 `logger = logging.getLogger(__name__)`가 반복되어 있어 실행 시 핸들러 중복 또는 로그 파일 경합 가능.
- 데이터/백업/로그 접근이 광범위: `historical_data`, `backups`, `logs` 등 대형 폴더를 여러 모듈에서 직접 사용.

권장 우선순위 (단계적)
1) 안전하고 빠른 조치 (로우 리스크)
   - 모든 모듈에서의 `logging.basicConfig` 제거 후 중앙화된 로거(예: `src/log_manager.py`)를 통해 설정.
   - plotting/import heavy modules는 런타임이 필요한 경우 lazy import로 변경 (함수 내부에서 import).
   - `.vscode/settings.json`에서 이미 제외된 대형 폴더를 실제로 코드에서 접근할 때는 경로를 환경변수로 분리.

2) 중간 리팩토리
   - `data_access` 모듈로 백업/히스토리컬 데이터 접근 통합.
   - `visualization` 모듈로 plotting 코드 분리.
   - 설정(로그 경로, 백업 경로)을 중앙 `config`로 이동.

3) 심층 리팩토리 (테스트 필요)
   - lazy loading 도구 적용(예: importlib), 대형 데이터 처리는 메모리-효율적 스트리밍으로 전환.
   - 병렬/비동기 I/O로 다운로드/처리 개선.

다음 작업 제안
- 자동 스캐너(`tools/find_heavy_imports_and_logging.py`)로 정확한 파일 목록과 라인 번호를 추출합니다.
- 안전 패치: `logging` 중복 제거 예시 패치 생성(작은 PR) — 승인 후 적용.

증거: repo-wide search 결과(heavy imports, logs, backups 등)는 자동 스캐너로 보강 예정.
