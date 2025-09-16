"""
?쒖뒪??紐⑤땲???뚯뒪??諛?API ?쒕쾭 ?쒖옉
"""

from system_monitor import SystemMonitor
import time

def main():
    print("=== PassivBot ?쒖뒪??紐⑤땲???뚯뒪??===")
    
    # 紐⑤땲???앹꽦
    monitor = SystemMonitor()
    print(f"紐⑤땲???앹꽦 ?꾨즺. ?ㅼ젙???쒕퉬?? {len(monitor.services)}媛?)
    
    # ?꾩옱 ?곹깭 ?뺤씤
    status = monitor.get_status()
    print("\n?꾩옱 ?쒖뒪???곹깭:")
    print(f"- CPU ?ъ슜瑜? {status['system_info']['cpu_percent']:.1f}%")
    print(f"- 硫붾え由??ъ슜瑜? {status['system_info']['memory_percent']:.1f}%")
    print(f"- ?붿뒪???ъ슜瑜? {status['system_info']['disk_percent']:.1f}%")
    
    print("\n?쒕퉬???곹깭:")
    for name, service in status['services'].items():
        status_text = "???뺤긽" if service['healthy'] else "???ㅻ쪟"
        print(f"- {service['name']} (?ы듃 {service['port']}): {status_text}")
    
    # API ?쒕쾭 ?쒖옉 ?쒕룄
    print("\n=== API ?쒕쾭 ?쒖옉 ?쒕룄 ===")
    api_service = monitor.services.get('api_server')
    if api_service:
        print(f"API ?쒕쾭 ?쒖옉 以?.. (?ы듃: {api_service.port})")
        success = monitor.start_service(api_service)
        if success:
            print("??API ?쒕쾭 ?쒖옉 ?깃났!")
        else:
            print("??API ?쒕쾭 ?쒖옉 ?ㅽ뙣!")
        
        # 5珥????곹깭 ?ы솗??
        print("5珥????곹깭 ?ы솗??..")
        time.sleep(5)
        
        is_healthy, health_status = monitor.check_service_health(api_service)
        print(f"API ?쒕쾭 ?ъ뒪 泥댄겕: {health_status}")
    
    # 紐⑤땲?곕쭅 ?쒖옉
    print("\n=== 紐⑤땲?곕쭅 ?쒖옉 ===")
    monitor.start_monitoring()
    print("紐⑤땲?곕쭅???쒖옉?섏뿀?듬땲??")
    print("10珥덇컙 紐⑤땲?곕쭅 ?숈옉???뺤씤?⑸땲??..")
    
    for i in range(10):
        time.sleep(1)
        print(f"紐⑤땲?곕쭅 以?.. ({i+1}/10)")
    
    # 理쒖쥌 ?곹깭 ?뺤씤
    final_status = monitor.get_status()
    print("\n=== 理쒖쥌 ?곹깭 ===")
    for name, service in final_status['services'].items():
        status_text = "???뺤긽" if service['healthy'] else "???ㅻ쪟"
        print(f"- {service['name']}: {status_text}")
    
    print("\n?뚯뒪???꾨즺!")

if __name__ == "__main__":
    main()

