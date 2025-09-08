import logging
import os
from datetime import datetime

class LogManager:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 로그 파일 설정
        self.log_file = os.path.join(
            log_dir, 
            f"passivbot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
        
        # 로거 설정
        self.logger = logging.getLogger("passivbot")
        self.logger.setLevel(logging.INFO)
        
        # 파일 핸들러
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setLevel(logging.INFO)
        
        # 포맷터
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
    
    def get_latest_logs(self, lines=100):
        """최근 로그 반환"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                logs = f.readlines()
                return logs[-lines:]
        except Exception as e:
            return [f"Error reading logs: {str(e)}"]
    
    def log_trade(self, symbol, side, amount, price):
        """거래 로그"""
        self.logger.info(
            f"Trade: {symbol} {side} {amount} @ {price}"
        )
    
    def log_error(self, error_message):
        """에러 로그"""
        self.logger.error(f"Error: {error_message}")
    
    def log_status(self, status):
        """상태 로그"""
        self.logger.info(f"Status: {status}")
