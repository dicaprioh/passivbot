"""
?쒖뒪???ㅼ젙 ?쒕퉬???쒖옉 ?ㅽ겕由쏀듃
"""

import sys
from pathlib import Path

# 寃쎈줈 ?ㅼ젙
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from port_manager import get_port_manager

def main():
    print("=== ?쒖뒪???ㅼ젙 ?쒕퉬???쒖옉 ===")
    
    port_manager = get_port_manager()
    
    # 湲곗〈 ?꾨줈?몄뒪 ?뺣━
    print("1. 湲곗〈 ?꾨줈?몄뒪 ?뺣━ 以?..")
    port_manager.cleanup_dead_processes()
    
    # ?쒖뒪???ㅼ젙 ?쒕퉬???쒖옉
    print("2. ?쒖뒪???ㅼ젙 ?쒕퉬???쒖옉 以?..")
    success, message, port = port_manager.start_service('system_settings')
    
    if success:
        print(f"???쒖뒪???ㅼ젙 ?쒕퉬?ㅺ? ?깃났?곸쑝濡??쒖옉?섏뿀?듬땲??")
        print(f"   ?ы듃: {port}")
        print(f"   URL: http://localhost:{port}")
    else:
        print(f"???쒖뒪???ㅼ젙 ?쒕퉬???쒖옉 ?ㅽ뙣: {message}")
        return False
    
    # ?쒕퉬???곹깭 ?뺤씤
    print("\n3. ?쒕퉬???곹깭 ?뺤씤...")
    status = port_manager.get_service_status()
    
    for service_name, service_info in status.items():
        status_icon = "?윟" if service_info['status'] == 'running' else "?뵶"
        print(f"   {status_icon} {service_info['name']}: {service_info['status']}")
        if service_info['status'] == 'running':
            print(f"      URL: {service_info['url']}")
    
    return True

if __name__ == "__main__":
    main()

