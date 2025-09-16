import logging
import os
from datetime import datetime

class LogManager:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 濡쒓렇 ?뚯씪 ?ㅼ젙
        self.log_file = os.path.join(
            log_dir, 
            f"passivbot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
        
        # 濡쒓굅 ?ㅼ젙
        self.logger = logging.getLogger("passivbot")
        self.logger.setLevel(logging.INFO)
        
        # ?뚯씪 ?몃뱾??
        file_handler = logging.FileHandler(self.log_file)
        file_handler.setLevel(logging.INFO)
        
        # ?щ㎎??
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
    
    def get_latest_logs(self, lines=100):
        """理쒓렐 濡쒓렇 諛섑솚"""
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                logs = f.readlines()
                return logs[-lines:]
        except Exception as e:
            return [f"Error reading logs: {str(e)}"]
    
    def log_trade(self, symbol, side, amount, price):
        """嫄곕옒 濡쒓렇"""
        self.logger.info(
            f"Trade: {symbol} {side} {amount} @ {price}"
        )
    
    def log_error(self, error_message):
        """?먮윭 濡쒓렇"""
        self.logger.error(f"Error: {error_message}")
    
    def log_status(self, status):
        """?곹깭 濡쒓렇"""
        self.logger.info(f"Status: {status}")

