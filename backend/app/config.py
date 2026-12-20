import os

from dotenv import load_dotenv

load_dotenv()  # đọc backend/.env nếu có (không ghi đè biến môi trường đã đặt)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mocviet.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-doi-khi-nop-bai")
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "12"))
THOI_LUONG_SU_DUNG_BAN_GIO = float(os.getenv("THOI_LUONG_SU_DUNG_BAN_GIO", "2"))  # RB4
THOI_GIAN_GIU_BAN_PHUT = int(os.getenv("THOI_GIAN_GIU_BAN_PHUT", "15"))  # RB6
VAT_RATE = float(os.getenv("VAT_RATE", "0.0"))  # RB14
