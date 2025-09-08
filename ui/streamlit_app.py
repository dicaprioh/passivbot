import streamlit as st
import requests
import json
import os

st.set_page_config(page_title="Passivbot 컨트롤 패널", layout="wide")
st.title("Passivbot MVP 컨트롤 패널")

# 전략/계좌 설정 파일 업로드 및 수정
st.header("설정 파일 업로드 및 수정")
config_file = st.file_uploader("설정 파일 업로드 (예: myconfig.json)", type=["json"])
if config_file:
    config_path = os.path.join("uploaded_config.json")
    with open(config_path, "wb") as f:
        f.write(config_file.read())
    st.success(f"설정 파일이 {config_path}로 저장되었습니다.")
    # 간단한 json 편집기
    with open(config_path, "r", encoding="utf-8") as f:
        config_data = json.load(f)
    edited = st.text_area("설정 파일 내용 수정", value=json.dumps(config_data, indent=2), height=300)
    if st.button("수정 내용 저장"):
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(edited)
        st.success("설정 파일이 수정되었습니다.")
else:
    config_path = None

# 봇 실행/중지 버튼 (REST API 예시)
st.header("봇 제어")
api_url = st.text_input("API 서버 주소 입력", value="http://localhost:8002")
manual_config_path = st.text_input("설정 파일 경로 직접 입력 (선택)", value="configs/myconfig.json")

col_status, col_diag = st.columns(2)

with col_status:
    st.subheader("API 서버 상태:")
    try:
        response = requests.get(f"{api_url}/status", timeout=5)
        if response.status_code == 200:
            st.json(response.json())
        else:
            st.error(f"API 서버 오류: HTTP {response.status_code}\n본문: {response.text[:500]}")
    except requests.exceptions.ConnectionError:
        st.error("API 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인해주세요.")
    except json.JSONDecodeError as e:
        st.error(f"응답 데이터 파싱 실패: {str(e)}")
    except Exception as e:
        st.error(f"오류: {str(e)}")

with col_diag:
    st.subheader("연결 점검")
    c1, c2 = st.columns(2)
    if c1.button("헬스체크"):
        try:
            r = requests.get(f"{api_url}/health", timeout=5)
            st.write(r.status_code)
            st.code(r.text)
        except Exception as e:
            st.error(str(e))
    if c2.button("진단( /diag )"):
        try:
            r = requests.get(f"{api_url}/diag", timeout=5)
            st.code(r.text)
            try:
                st.json(r.json())
            except Exception:
                pass
        except Exception as e:
            st.error(str(e))
col1, col2 = st.columns(2)
with col1:
    if st.button("사전 점검(Preflight)"):
        chosen = config_path or manual_config_path
        try:
            resp = requests.post(f"{api_url}/preflight", json={"config_path": chosen}, timeout=10)
            st.code(resp.text)
            if resp.ok:
                try:
                    st.json(resp.json())
                except Exception:
                    pass
        except Exception as e:
            st.error(str(e))
    if st.button("봇 시작"):
        chosen = config_path or manual_config_path
        try:
            resp = requests.post(f"{api_url}/start", json={"config_path": chosen}, timeout=10)
            st.info(f"봇 시작: {resp.text}")
        except Exception as e:
            st.error(str(e))
with col2:
    if st.button("봇 중지"):
        resp = requests.post(f"{api_url}/stop")
        st.info(f"봇 중지: {resp.text}")

# 실시간 상태(잔고, 포지션, 주문 등) 표시
st.header("실시간 상태 정보")
status_placeholder = st.empty()
refresh_interval = st.number_input("자동 새로고침(초)", min_value=1, max_value=60, value=5)
if st.button("상태 새로고침"):
    try:
        status = requests.get(f"{api_url}/status").json()
        status_placeholder.json(status)
    except Exception as e:
        st.error(f"상태 정보 불러오기 실패: {e}")

import time
auto_refresh = st.checkbox("자동 새로고침 활성화")
if auto_refresh:
    while True:
        try:
            status = requests.get(f"{api_url}/status").json()
            status_placeholder.json(status)
        except Exception as e:
            status_placeholder.error(f"상태 정보 불러오기 실패: {e}")
        time.sleep(refresh_interval)

# 백테스트 결과 시각화(그래프 등)
st.header("백테스트 결과 시각화")
if st.button("백테스트 실행"):
    if config_path:
        resp = requests.post(f"{api_url}/backtest", json={"config_path": config_path})
        if resp.status_code == 200:
            result = resp.json()
            st.line_chart(result.get("equity_curve", []))
            st.write(result)
        else:
            st.error(f"백테스트 실패: {resp.text}")
    else:
        st.warning("설정 파일을 먼저 업로드하세요.")

# 알림 기능 안내
st.header("알림 기능")
st.markdown("Telegram/Discord 연동은 API 서버 또는 passivbot에서 직접 구현해야 합니다. API 서버에 알림 설정 기능을 추가하세요.")
