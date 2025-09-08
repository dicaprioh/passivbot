import telegram
import logging
from typing import Optional

class NotificationManager:
    def __init__(self, telegram_token: Optional[str] = None, telegram_chat_id: Optional[str] = None):
        self.telegram_token = telegram_token
        self.telegram_chat_id = telegram_chat_id
        self.telegram_bot = None
        if telegram_token and telegram_chat_id:
            try:
                self.telegram_bot = telegram.Bot(token=telegram_token)
            except Exception as e:
                logging.error(f"Failed to initialize Telegram bot: {e}")

    async def send_telegram(self, message: str) -> bool:
        """텔레그램으로 메시지 전송"""
        if not self.telegram_bot or not self.telegram_chat_id:
            return False
        try:
            await self.telegram_bot.send_message(
                chat_id=self.telegram_chat_id,
                text=message
            )
            return True
        except Exception as e:
            logging.error(f"Failed to send Telegram message: {e}")
            return False

    async def notify_trade(self, symbol: str, side: str, amount: float, price: float) -> None:
        """거래 발생 시 알림"""
        message = f"거래 알림:\n심볼: {symbol}\n방향: {side}\n수량: {amount}\n가격: {price}"
        await self.send_telegram(message)

    async def notify_error(self, error_message: str) -> None:
        """에러 발생 시 알림"""
        message = f"에러 알림:\n{error_message}"
        await self.send_telegram(message)

    async def notify_status(self, status: dict) -> None:
        """상태 변경 시 알림"""
        message = f"상태 알림:\n잔고: {status.get('balance')}\n포지션 수: {len(status.get('positions', []))}"
        await self.send_telegram(message)
