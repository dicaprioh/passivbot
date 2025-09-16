#!/usr/bin/env python3
"""
Security Configuration and Monitoring
蹂댁븞 ?ㅼ젙 諛?紐⑤땲?곕쭅 ?꾧뎄
"""

import os
import json
import hashlib
import base64
import time
from cryptography.fernet import Fernet
from pathlib import Path
import logging
from typing import Dict, List, Optional
import re

class SecurityManager:
    def __init__(self, project_root: str = None):
        self.project_root = project_root or self._find_project_root()
        self.setup_logging()
        self.key_file = os.path.join(self.project_root, ".security", "master.key")
        self.ensure_security_dir()
        
    def _find_project_root(self) -> str:
        current = Path(__file__).resolve()
        while current.parent != current:
            if (current / "src" / "backtest.py").exists():
                return str(current)
            current = current.parent
        return os.getcwd()
        
    def setup_logging(self):
        """蹂댁븞 濡쒓퉭 ?ㅼ젙"""
        log_dir = os.path.join(self.project_root, "logs")
        os.makedirs(log_dir, exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - SECURITY - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(os.path.join(log_dir, "security.log")),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def ensure_security_dir(self):
        """蹂댁븞 ?붾젆?좊━ ?앹꽦"""
        security_dir = os.path.join(self.project_root, ".security")
        os.makedirs(security_dir, exist_ok=True)
        
        # .gitignore??蹂댁븞 ?붾젆?좊━ 異붽?
        gitignore_path = os.path.join(self.project_root, ".gitignore")
        gitignore_content = ""
        if os.path.exists(gitignore_path):
            with open(gitignore_path, 'r') as f:
                gitignore_content = f.read()
        
        if ".security/" not in gitignore_content:
            with open(gitignore_path, 'a') as f:
                f.write("\n# Security files\n.security/\n")

    def generate_master_key(self) -> bytes:
        """留덉뒪?????앹꽦"""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            os.chmod(self.key_file, 0o600)  # ?뚯쑀?먮쭔 ?쎄린 媛??
            self.logger.info("??留덉뒪?????앹꽦??)
            return key

    def encrypt_api_keys(self, api_keys: Dict) -> Dict:
        """API ???뷀샇??""
        key = self.generate_master_key()
        fernet = Fernet(key)
        
        encrypted_keys = {}
        for exchange, config in api_keys.items():
            if isinstance(config, dict) and any(k in config for k in ['key', 'secret', 'passphrase']):
                encrypted_config = config.copy()
                
                if 'key' in config:
                    encrypted_config['key'] = fernet.encrypt(config['key'].encode()).decode()
                if 'secret' in config:
                    encrypted_config['secret'] = fernet.encrypt(config['secret'].encode()).decode()
                if 'passphrase' in config:
                    encrypted_config['passphrase'] = fernet.encrypt(config['passphrase'].encode()).decode()
                
                encrypted_keys[exchange] = encrypted_config
            else:
                encrypted_keys[exchange] = config
                
        return encrypted_keys

    def decrypt_api_keys(self, encrypted_keys: Dict) -> Dict:
        """API ??蹂듯샇??""
        key = self.generate_master_key()
        fernet = Fernet(key)
        
        decrypted_keys = {}
        for exchange, config in encrypted_keys.items():
            if isinstance(config, dict) and any(k in config for k in ['key', 'secret', 'passphrase']):
                decrypted_config = config.copy()
                
                try:
                    if 'key' in config and len(config['key']) > 50:  # ?뷀샇?붾맂 ??湲몄씠 泥댄겕
                        decrypted_config['key'] = fernet.decrypt(config['key'].encode()).decode()
                    if 'secret' in config and len(config['secret']) > 50:
                        decrypted_config['secret'] = fernet.decrypt(config['secret'].encode()).decode()
                    if 'passphrase' in config and len(config['passphrase']) > 20:
                        decrypted_config['passphrase'] = fernet.decrypt(config['passphrase'].encode()).decode()
                except Exception as e:
                    self.logger.warning(f"??蹂듯샇???ㅽ뙣 ({exchange}): {e}")
                    decrypted_config = config
                
                decrypted_keys[exchange] = decrypted_config
            else:
                decrypted_keys[exchange] = config
                
        return decrypted_keys

    def validate_api_keys(self) -> List[str]:
        """API ??蹂댁븞 寃利?""
        issues = []
        
        api_keys_file = os.path.join(self.project_root, "api-keys.json")
        if not os.path.exists(api_keys_file):
            issues.append("API ???뚯씪??議댁옱?섏? ?딆뒿?덈떎")
            return issues
        
        try:
            with open(api_keys_file, 'r') as f:
                api_keys = json.load(f)
            
            for exchange, config in api_keys.items():
                if isinstance(config, dict):
                    # ?섎뱶肄붾뵫????泥댄겕
                    if config.get('key') == 'key':
                        issues.append(f"{exchange}: API ?ㅺ? 湲곕낯媛믪쑝濡??ㅼ젙??)
                    if config.get('secret') == 'secret':
                        issues.append(f"{exchange}: Secret??湲곕낯媛믪쑝濡??ㅼ젙??)
                    
                    # ??湲몄씠 泥댄겕
                    if 'key' in config and len(config['key']) < 10:
                        issues.append(f"{exchange}: API ?ㅺ? ?덈Т 吏㏃뒿?덈떎")
                    if 'secret' in config and len(config['secret']) < 10:
                        issues.append(f"{exchange}: Secret???덈Т 吏㏃뒿?덈떎")
                        
        except Exception as e:
            issues.append(f"API ???뚯씪 ?쎄린 ?ㅻ쪟: {e}")
        
        return issues

    def check_file_permissions(self) -> List[str]:
        """?뚯씪 沅뚰븳 泥댄겕"""
        issues = []
        sensitive_files = [
            "api-keys.json",
            "ui/uploaded_config.json",
            ".security/master.key"
        ]
        
        for file_path in sensitive_files:
            full_path = os.path.join(self.project_root, file_path)
            if os.path.exists(full_path):
                try:
                    stat_info = os.stat(full_path)
                    # Windows?먯꽌??沅뚰븳 泥댄겕媛 ?쒗븳??
                    if os.name != 'nt':  # Unix 怨꾩뿴?먯꽌留?
                        if stat_info.st_mode & 0o077:  # ?ㅻⅨ ?ъ슜?먭? ?쎌쓣 ???덉쓬
                            issues.append(f"{file_path}: ?뚯씪 沅뚰븳???덈Т ?대젮?덉뒿?덈떎")
                except Exception as e:
                    issues.append(f"{file_path}: 沅뚰븳 泥댄겕 ?ㅽ뙣 - {e}")
        
        return issues

    def scan_for_secrets(self) -> List[str]:
        """肄붾뱶?먯꽌 ?섎뱶肄붾뵫???쒗겕由??ㅼ틪"""
        issues = []
        secret_patterns = [
            (r'["\']sk-[a-zA-Z0-9]{48}["\']', 'OpenAI API Key'),
            (r'["\'][A-Za-z0-9]{32}["\']', 'Possible API Key'),
            (r'password\s*=\s*["\'][^"\']+["\']', 'Hardcoded Password'),
            (r'secret\s*=\s*["\'][^"\']+["\']', 'Hardcoded Secret'),
        ]
        
        code_dirs = ['src', 'api', 'ui', 'tools']
        
        for code_dir in code_dirs:
            code_path = os.path.join(self.project_root, code_dir)
            if os.path.exists(code_path):
                for root, dirs, files in os.walk(code_path):
                    for file in files:
                        if file.endswith('.py'):
                            file_path = os.path.join(root, file)
                            try:
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    content = f.read()
                                
                                for pattern, description in secret_patterns:
                                    if re.search(pattern, content, re.IGNORECASE):
                                        relative_path = os.path.relpath(file_path, self.project_root)
                                        issues.append(f"{relative_path}: {description} 諛쒓껄 媛?μ꽦")
                            except Exception as e:
                                continue
        
        return issues

    def create_secure_config_template(self) -> Dict:
        """蹂댁븞 媛뺥솕???ㅼ젙 ?쒗뵆由?""
        return {
            "security": {
                "enable_encryption": True,
                "log_api_calls": True,
                "rate_limiting": {
                    "enabled": True,
                    "max_requests_per_minute": 60,
                    "max_requests_per_hour": 1000
                },
                "access_control": {
                    "allowed_ips": ["127.0.0.1", "localhost"],
                    "require_authentication": False,
                    "session_timeout_minutes": 30
                },
                "monitoring": {
                    "log_failed_requests": True,
                    "alert_on_suspicious_activity": True,
                    "max_failed_attempts": 5
                }
            },
            "risk_management": {
                "max_daily_loss_pct": 2.0,
                "max_position_size_pct": 10.0,
                "stop_trading_on_large_loss": True,
                "emergency_stop_loss_pct": 5.0,
                "require_confirmation_for_large_trades": True
            },
            "backup": {
                "auto_backup_config": True,
                "backup_interval_hours": 6,
                "max_backups": 10,
                "backup_encryption": True
            }
        }

    def perform_security_audit(self) -> Dict:
        """蹂댁븞 媛먯궗 ?섑뻾"""
        audit_results = {
            "timestamp": time.time(),
            "api_key_issues": self.validate_api_keys(),
            "file_permission_issues": self.check_file_permissions(),
            "secret_scan_issues": self.scan_for_secrets(),
            "recommendations": []
        }
        
        # 沅뚯옣?ы빆 ?앹꽦
        total_issues = len(audit_results["api_key_issues"]) + \
                      len(audit_results["file_permission_issues"]) + \
                      len(audit_results["secret_scan_issues"])
        
        if total_issues == 0:
            audit_results["recommendations"].append("??蹂댁븞 寃???듦낵!")
        else:
            audit_results["recommendations"].extend([
                "?뵍 API ???뷀샇??怨좊젮",
                "?뱚 誘쇨컧???뚯씪 沅뚰븳 媛뺥솕",
                "?뵇 ?뺢린?곸씤 蹂댁븞 ?ㅼ틪 ?ㅼ떆",
                "?뱥 蹂댁븞 濡쒓렇 紐⑤땲?곕쭅",
                "?슚 鍮꾩젙???쒕룞 ?뚮┝ ?ㅼ젙"
            ])
        
        # 寃곌낵 ???
        audit_file = os.path.join(self.project_root, "logs", "security_audit.json")
        with open(audit_file, 'w') as f:
            json.dump(audit_results, f, indent=2)
        
        self.logger.info(f"蹂댁븞 媛먯궗 ?꾨즺: {total_issues}媛??댁뒋 諛쒓껄")
        return audit_results

def main():
    import time
    
    security = SecurityManager()
    
    print("?뵏 蹂댁븞 ?ㅼ젙 媛뺥솕 ?꾧뎄")
    print("=" * 50)
    
    # 蹂댁븞 媛먯궗 ?섑뻾
    print("\n?뵇 蹂댁븞 媛먯궗 ?ㅽ뻾 以?..")
    audit_results = security.perform_security_audit()
    
    print(f"\n?뱤 媛먯궗 寃곌낵:")
    print(f"API ???댁뒋: {len(audit_results['api_key_issues'])}媛?)
    print(f"?뚯씪 沅뚰븳 ?댁뒋: {len(audit_results['file_permission_issues'])}媛?)
    print(f"?쒗겕由??ㅼ틪 ?댁뒋: {len(audit_results['secret_scan_issues'])}媛?)
    
    # ?곸꽭 ?댁뒋 異쒕젰
    all_issues = (audit_results["api_key_issues"] + 
                 audit_results["file_permission_issues"] + 
                 audit_results["secret_scan_issues"])
    
    if all_issues:
        print("\n?좑툘 諛쒓껄???댁뒋??")
        for issue in all_issues:
            print(f"  ??{issue}")
    
    print("\n?뮕 沅뚯옣?ы빆:")
    for rec in audit_results["recommendations"]:
        print(f"  {rec}")
    
    # 蹂댁븞 ?ㅼ젙 ?쒗뵆由??앹꽦
    template = security.create_secure_config_template()
    template_file = os.path.join(security.project_root, "configs", "security_template.json")
    with open(template_file, 'w') as f:
        json.dump(template, f, indent=2)
    
    print(f"\n?뱞 蹂댁븞 ?ㅼ젙 ?쒗뵆由??앹꽦?? {template_file}")
    
    return audit_results

if __name__ == "__main__":
    main()

