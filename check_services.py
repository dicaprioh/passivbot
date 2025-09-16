"""
?쒕퉬???곹깭 紐⑤땲?곕쭅 ?꾧뎄
"""

import json
import psutil
from pathlib import Path
from datetime import datetime

def check_service_status():
    """?쒕퉬???곹깭 ?뺤씤"""
    base_dir = Path(__file__).parent
    status_file = base_dir / "service_status.json"
    
    print("=== PassivBot ?쒕퉬???곹깭 ===")
    print(f"?쒓컙: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    if not status_file.exists():
        print("???쒕퉬???곹깭 ?뚯씪??李얠쓣 ???놁뒿?덈떎.")
        print("   諛깃렇?쇱슫???쒕퉬?ㅺ? ?ㅽ뻾?섍퀬 ?덉? ?딆? 寃?媛숈뒿?덈떎.")
        return
    
    try:
        with open(status_file, 'r', encoding='utf-8') as f:
            status = json.load(f)
        
        # 留ㅻ땲? ?꾨줈?몄뒪 ?뺤씤
        manager_pid = status.get('manager_pid')
        if manager_pid:
            try:
                manager_process = psutil.Process(manager_pid)
                if manager_process.is_running():
                    print(f"?윟 ?쒕퉬??留ㅻ땲?: ?ㅽ뻾 以?(PID: {manager_pid})")
                else:
                    print(f"?뵶 ?쒕퉬??留ㅻ땲?: 以묒???(PID: {manager_pid})")
            except psutil.NoSuchProcess:
                print(f"?뵶 ?쒕퉬??留ㅻ땲?: ?꾨줈?몄뒪 ?놁쓬 (PID: {manager_pid})")
        
        print()
        
        # 媛쒕퀎 ?쒕퉬???곹깭
        services = status.get('services', {})
        if services:
            print("?뱤 ?쒕퉬??紐⑸줉:")
            
            running_count = 0
            total_count = len(services)
            
            for service_name, service_info in services.items():
                pid = service_info.get('pid')
                port = service_info.get('port')
                name = service_info.get('name')
                url = service_info.get('url')
                
                # ?꾨줈?몄뒪 ?ㅽ뻾 ?곹깭 ?뺤씤
                is_running = False
                if pid:
                    try:
                        process = psutil.Process(pid)
                        is_running = process.is_running()
                    except psutil.NoSuchProcess:
                        pass
                
                # ?ы듃 ?ъ슜 ?곹깭 ?뺤씤
                port_in_use = False
                if port:
                    for conn in psutil.net_connections():
                        if conn.laddr.port == port and conn.status == 'LISTEN':
                            port_in_use = True
                            break
                
                status_icon = "?윟" if is_running and port_in_use else "?뵶"
                status_text = "?ㅽ뻾 以? if is_running and port_in_use else "以묒???
                
                if is_running and port_in_use:
                    running_count += 1
                
                print(f"   {status_icon} {name}")
                print(f"      ?곹깭: {status_text}")
                if pid:
                    print(f"      PID: {pid}")
                if port:
                    print(f"      ?ы듃: {port}")
                if url and is_running and port_in_use:
                    print(f"      URL: {url}")
                print()
            
            # ?붿빟
            print("-" * 50)
            print(f"?뱢 ?붿빟: {running_count}/{total_count} ?쒕퉬???ㅽ뻾 以?)
            
            if running_count == total_count:
                print("??紐⑤뱺 ?쒕퉬?ㅺ? ?뺤긽 ?ㅽ뻾 以묒엯?덈떎!")
            elif running_count > 0:
                print("?좑툘 ?쇰? ?쒕퉬?ㅺ? 以묒??섏뼱 ?덉뒿?덈떎.")
            else:
                print("??紐⑤뱺 ?쒕퉬?ㅺ? 以묒??섏뼱 ?덉뒿?덈떎.")
        
        else:
            print("?벊 ?ㅽ뻾 以묒씤 ?쒕퉬?ㅺ? ?놁뒿?덈떎.")
        
        # 留덉?留??낅뜲?댄듃 ?쒓컙
        last_update = status.get('last_update')
        if last_update:
            print(f"\n?븩 留덉?留??낅뜲?댄듃: {last_update}")
    
    except Exception as e:
        print(f"???곹깭 ?뺤씤 以??ㅻ쪟 諛쒖깮: {e}")

def show_quick_links():
    """鍮좊Ⅸ 留곹겕 ?쒖떆"""
    print("\n?뵕 鍮좊Ⅸ 留곹겕:")
    print("   ?렜 ?쒕퉬??愿由ъ옄: http://localhost:8500")
    print("   ?쨼 硫붿씤 ?좏뵆由ъ??댁뀡: http://localhost:8501")
    print("   ?숋툘 ?쒖뒪???ㅼ젙: http://localhost:8522")
    print("   ?뮳 ?ъ옄?ㅼ젙: http://localhost:8523")
    print("   ?렞 ?щ낵愿由? http://localhost:8532")

def main():
    """硫붿씤 ?⑥닔"""
    check_service_status()
    show_quick_links()

if __name__ == "__main__":
    main()

