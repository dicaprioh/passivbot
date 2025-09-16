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
        """?붾젅洹몃옩?쇰줈 硫붿떆吏 ?꾩넚"""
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
        """嫄곕옒 諛쒖깮 ???뚮┝"""
        message = f"嫄곕옒 ?뚮┝:\n?щ낵: {symbol}\n諛⑺뼢: {side}\n?섎웾: {amount}\n媛寃? {price}"
        await self.send_telegram(message)

    async def notify_error(self, error_message: str) -> None:
        """?먮윭 諛쒖깮 ???뚮┝"""
        message = f"?먮윭 ?뚮┝:\n{error_message}"
        await self.send_telegram(message)

    async def notify_status(self, status: dict) -> None:
        """?곹깭 蹂寃????뚮┝"""
        message = f"?곹깭 ?뚮┝:\n?붽퀬: {status.get('balance')}\n?ъ????? {len(status.get('positions', []))}"
        await self.send_telegram(message)

