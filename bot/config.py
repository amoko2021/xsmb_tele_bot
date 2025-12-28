import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
WEB_SERVER_HOST = os.getenv("WEB_SERVER_HOST")
WEB_SERVER_PORT = int(os.getenv("WEB_SERVER_PORT", 8080))
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH")
WEBHOOK_URL = os.getenv("RAILWAY_PUBLIC_DOMAIN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
BOT_LINK = os.getenv("BOT_LINK")
CHANNEL_ID = os.getenv("CHANNEL_ID")
WELCOME_BONUS = int(os.getenv("WELCOME_BONUS", 0))
INVITE_BONUS = int(os.getenv("INVITE_BONUS", 0))
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
CAPCHA_VERIFY_URL = os.getenv("CAPCHA_VERIFY_URL")
REWARD_AMOUNT = int(os.getenv("REWARD_AMOUNT"))
