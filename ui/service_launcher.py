"""
?듯빀 ?쒕퉬???곗쿂 - 紐⑤뱺 UI ?쒕퉬?ㅻ? ??踰덉뿉 愿由?
"""

import streamlit as st
import sys
import time
from pathlib import Path

# 寃쎈줈 ?ㅼ젙
current_dir = Path(__file__).parent
sys.path.append(str(current_dir.parent))

from ui.port_manager import get_port_manager

def main():
    st.set_page_config(
        page_title="PassivBot ?쒕퉬??愿由ъ옄",
        page_icon="??",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("?? PassivBot ?듯빀 ?쒕퉬??愿由ъ옄")
    st.markdown("---")
    
    port_manager = get_port_manager()
    
    # ?ъ씠?쒕컮 - 鍮좊Ⅸ ?≪뀡
    with st.sidebar:
        st.header("?렜 鍮좊Ⅸ ?≪뀡")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("?윟 紐⑤뱺 ?쒕퉬???쒖옉", use_container_width=True):
                with st.spinner("?쒕퉬?ㅻ뱾???쒖옉?섎뒗 以?.."):
                    results = port_manager.start_all_services()
                    
                    for service_name, (success, message, port) in results.items():
                        if success:
                            st.success(f"??{service_name}: ?ы듃 {port}")
                        else:
                            st.error(f"??{service_name}: {message}")
                    
                    time.sleep(2)
                    st.rerun()
        
        with col2:
            if st.button("?뵶 紐⑤뱺 ?쒕퉬??以묒?", use_container_width=True):
                with st.spinner("?쒕퉬?ㅻ뱾??以묒??섎뒗 以?.."):
                    results = port_manager.stop_all_services()
                    
                    for service_name, success in results.items():
                        if success:
                            st.success(f"??{service_name} 以묒???)
                        else:
                            st.error(f"??{service_name} 以묒? ?ㅽ뙣")
                    
                    time.sleep(1)
                    st.rerun()
        
        st.markdown("---")
        
        # ?먮룞 ?덈줈怨좎묠
        auto_refresh = st.checkbox("?봽 ?먮룞 ?덈줈怨좎묠 (10珥?", value=True)
        if auto_refresh:
            time.sleep(10)
            st.rerun()
    
    # 硫붿씤 ?곸뿭 - ?쒕퉬???곹깭
    st.header("?뱤 ?쒕퉬???곹깭 ??쒕낫??)
    
    # ?쒕퉬???곹깭 議고쉶
    status = port_manager.get_service_status()
    
    # ?꾩껜 ?곹깭 ?붿빟
    running_count = sum(1 for s in status.values() if s['status'] == 'running')
    total_count = len(status)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("?윟 ?ㅽ뻾 以?, running_count)
    with col2:
        st.metric("?뵶 以묒???, total_count - running_count)
    with col3:
        st.metric("?뱤 ?꾩껜 ?쒕퉬??, total_count)
    with col4:
        uptime_percentage = (running_count / total_count * 100) if total_count > 0 else 0
        st.metric("??媛?⑸쪧", f"{uptime_percentage:.0f}%")
    
    st.markdown("---")
    
    # 媛쒕퀎 ?쒕퉬??愿由?
    st.header("?뵩 媛쒕퀎 ?쒕퉬??愿由?)
    
    for service_name, service_info in status.items():
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 2])
            
            with col1:
                # ?쒕퉬???대쫫怨??곹깭
                status_icon = "?윟" if service_info['status'] == 'running' else "?뵶"
                st.markdown(f"**{status_icon} {service_info['name']}**")
                
                if service_info['status'] == 'running':
                    st.caption(f"?ы듃: {service_info['port']} | PID: {service_info['pid']}")
                else:
                    st.caption("?쒕퉬?ㅺ? 以묒??섏뼱 ?덉뒿?덈떎")
            
            with col2:
                # URL 留곹겕
                if service_info['url']:
                    st.link_button("?뵕 ?닿린", service_info['url'])
                else:
                    st.text("URL ?놁쓬")
            
            with col3:
                # ?쒖옉 ?쒓컙
                if service_info['started_at']:
                    started_time = service_info['started_at'][:19].replace('T', ' ')
                    st.caption(f"?쒖옉: {started_time}")
                else:
                    st.caption("?쒖옉 湲곕줉 ?놁쓬")
            
            with col4:
                # 媛쒕퀎 ?쒖옉 踰꾪듉
                if service_info['status'] != 'running':
                    if st.button(f"?띰툘 ?쒖옉", key=f"start_{service_name}"):
                        with st.spinner(f"{service_info['name']} ?쒖옉 以?.."):
                            success, message, port = port_manager.start_service(service_name)
                            
                            if success:
                                st.success(f"??{service_info['name']} ?쒖옉??(?ы듃: {port})")
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error(f"???쒖옉 ?ㅽ뙣: {message}")
                else:
                    st.text("?ㅽ뻾 以?)
            
            with col5:
                # 媛쒕퀎 以묒? 踰꾪듉
                if service_info['status'] == 'running':
                    if st.button(f"?뱄툘 以묒?", key=f"stop_{service_name}"):
                        with st.spinner(f"{service_info['name']} 以묒? 以?.."):
                            success = port_manager.stop_service(service_name)
                            
                            if success:
                                st.success(f"??{service_info['name']} 以묒???)
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error(f"??以묒? ?ㅽ뙣")
                else:
                    st.text("以묒???)
            
            st.markdown("---")
    
    # ?ы듃 ?ъ슜 ?꾪솴
    st.header("?뱢 ?ы듃 ?ъ슜 ?꾪솴")
    
    # ?ы듃 踰붿쐞蹂??꾪솴
    port_ranges = {
        "硫붿씤 ??: (8501, 8505),
        "?ъ옄?ㅼ젙": (8520, 8525),
        "?쒖뒪?쒖꽕??: (8526, 8530),
        "?щ낵愿由?: (8531, 8535),
        "API?쒕쾭": (8540, 8545),
        "諛깊뀒?ㅽ듃": (8546, 8550)
    }
    
    cols = st.columns(3)
    for i, (range_name, (start, end)) in enumerate(port_ranges.items()):
        with cols[i % 3]:
            used_ports = [s['port'] for s in status.values() 
                         if s['port'] and start <= s['port'] <= end]
            
            st.metric(
                f"?뵆 {range_name}",
                f"{len(used_ports)}/{end-start+1}",
                f"?ъ슜 以? {used_ports}" if used_ports else "?ъ슜 ?덊븿"
            )
    
    # ?쒖뒪???뺣낫
    st.header("?뮲 ?쒖뒪???뺣낫")
    
    col1, col2 = st.columns(2)
    with col1:
        st.info("?뵩 **?ы듃 愿由ъ옄 湲곕뒫**\n"
               "- ?먮룞 ?ы듃 ?좊떦\n"
               "- ?꾨줈?몄뒪 ?곹깭 紐⑤땲?곕쭅\n"
               "- 二쎌? ?꾨줈?몄뒪 ?먮룞 ?뺣━\n"
               "- ?쒕퉬??媛??섏〈??愿由?)
    
    with col2:
        st.success("??**媛쒖꽑?ы빆**\n"
                  "- ?ы듃 異⑸룎 ?닿껐\n"
                  "- ?먮룞 蹂듦뎄 硫붿빱?덉쬁\n"
                  "- ?듯빀 ?쒕퉬??愿由?n"
                  "- ?ㅼ떆媛??곹깭 紐⑤땲?곕쭅")

if __name__ == "__main__":
    main()

