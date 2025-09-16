"""
System Settings Manager
?ㅼ젙 ?뚯씪???쎄퀬 ?곕뒗 湲곕뒫???쒓났?섎뒗 紐⑤뱢
"""
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class SystemSettings:
    def __init__(self, config_path: str = "configs/system_settings.json"):
        self.config_path = Path(config_path)
        self.settings = self.load_settings()
    
    def load_settings(self) -> Dict[str, Any]:
        """?ㅼ젙 ?뚯씪 濡쒕뱶"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return self.get_default_settings()
        except Exception as e:
            print(f"Settings load error: {e}")
            return self.get_default_settings()
    
    def save_settings(self) -> bool:
        """?ㅼ젙 ?뚯씪 ???""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Settings save error: {e}")
            return False
    
    def get_default_settings(self) -> Dict[str, Any]:
        """湲곕낯 ?ㅼ젙 諛섑솚"""
        return {
            "health_check": {
                "enabled": True,
                "interval_minutes": 5,  # 遺??⑥쐞濡?蹂寃?
                "timeout_seconds": 5,
                "retry_attempts": 3,
                "ports_to_monitor": [8003, 8007, 8009, 8510, 8511, 8512, 8513, 8514]
            },
            "system": {
                "auto_cleanup_processes": True,
                "max_duplicate_processes": 2,
                "process_startup_delay": 2,
                "log_level": "INFO"
            },
            "api": {
                "cors_enabled": True,
                "request_timeout": 30,
                "max_concurrent_requests": 10
            },
            "ui": {
                "default_theme": "light",
                "auto_refresh_interval": 60,
                "show_debug_info": False
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """?ㅼ젙 媛?媛?몄삤湲?(???쒓린踰?吏??"""
        keys = key.split('.')
        value = self.settings
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """?ㅼ젙 媛??ㅼ젙?섍린 (???쒓린踰?吏??"""
        keys = key.split('.')
        target = self.settings
        
        # 以묎컙 寃쎈줈 ?앹꽦
        for k in keys[:-1]:
            if k not in target or not isinstance(target[k], dict):
                target[k] = {}
            target = target[k]
        
        # 理쒖쥌 媛??ㅼ젙
        target[keys[-1]] = value
    
    def get_health_check_interval(self) -> int:
        """?ъ뒪泥댄겕 媛꾧꺽 諛섑솚 (珥덈줈 蹂??"""
        minutes = self.get('health_check.interval_minutes', 5)
        return minutes * 60  # 遺꾩쓣 珥덈줈 蹂??
    
    def get_health_check_interval_minutes(self) -> int:
        """?ъ뒪泥댄겕 媛꾧꺽 諛섑솚 (遺?"""
        return self.get('health_check.interval_minutes', 5)
    
    def set_health_check_interval(self, seconds: int) -> None:
        """?ъ뒪泥댄겕 媛꾧꺽 ?ㅼ젙 (珥??⑥쐞 ?낅젰??遺꾩쑝濡?蹂??"""
        minutes = max(1, seconds // 60)  # 理쒖냼 1遺?
        self.set('health_check.interval_minutes', minutes)
    
    def set_health_check_interval_minutes(self, minutes: int) -> None:
        """?ъ뒪泥댄겕 媛꾧꺽 ?ㅼ젙 (遺??⑥쐞)"""
        self.set('health_check.interval_minutes', max(1, min(300, minutes)))  # 1~300遺??쒗븳
    
    def is_health_check_enabled(self) -> bool:
        """?ъ뒪泥댄겕 ?쒖꽦???щ?"""
        return self.get('health_check.enabled', True)
    
    def get_monitored_ports(self) -> list:
        """紐⑤땲?곕쭅???ы듃 紐⑸줉"""
        return self.get('health_check.ports_to_monitor', [8003, 8007, 8009])
    
    def get_process_startup_delay(self) -> int:
        """?꾨줈?몄뒪 ?쒖옉 吏???쒓컙"""
        return self.get('system.process_startup_delay', 2)


# ?꾩뿭 ?ㅼ젙 ?몄뒪?댁뒪
system_settings = SystemSettings()


if __name__ == "__main__":
    # ?뚯뒪??
    print("?㎦ STEP BY STEP ?ㅼ젙 ?쒖뒪???뚯뒪??)
    print("=" * 50)
    
    settings = SystemSettings()
    
    # 1. ?ㅼ젙 濡쒕뱶 ?뚯뒪??
    print(f"??1. ?ㅼ젙 濡쒕뱶: {settings.config_path}")
    
    # 2. 遺??⑥쐞 ?ъ뒪泥댄겕 媛꾧꺽 ?뚯뒪??
    interval_minutes = settings.get_health_check_interval_minutes()
    interval_seconds = settings.get_health_check_interval()
    print(f"??2. ?ъ뒪泥댄겕 媛꾧꺽: {interval_minutes}遺?({interval_seconds}珥?")
    
    # 3. ?뚮쭏 ?ㅼ젙 ?뚯뒪??
    theme = settings.get('ui.default_theme', 'light')
    print(f"??3. UI ?뚮쭏: {theme}")
    
    # 4. 紐⑤땲?곕쭅 ?ы듃 ?뚯뒪??
    ports = settings.get_monitored_ports()
    print(f"??4. 紐⑤땲?곕쭅 ?ы듃: {len(ports)}媛?- {ports}")
    
    # 5. ?ㅼ젙 ????뚯뒪??
    settings.set_health_check_interval_minutes(10)
    save_result = settings.save_settings()
    print(f"??5. ?ㅼ젙 ??? {save_result}")
    
    # 6. ?ㅼ젙 ?щ줈???뚯뒪??
    settings2 = SystemSettings()
    new_interval = settings2.get_health_check_interval_minutes()
    print(f"??6. ?ㅼ젙 ?щ줈?? {new_interval}遺?)
    
    print("=" * 50)
    print("?럦 紐⑤뱺 ?뚯뒪???꾨즺!")

