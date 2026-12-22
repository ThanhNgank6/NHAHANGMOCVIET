"""
Cấu hình môi trường kiểm thử chung.
Phải thiết lập DATABASE_URL trước khi các file test import app.
"""

import os

# Tất cả test dùng chung sẽ sử dụng database riêng.
os.environ["DATABASE_URL"] = "sqlite:///./test_mocviet.db"

# Xóa database kiểm thử cũ đúng một lần khi bắt đầu chạy pytest.
if os.path.exists("test_mocviet.db"):
    os.remove("test_mocviet.db")