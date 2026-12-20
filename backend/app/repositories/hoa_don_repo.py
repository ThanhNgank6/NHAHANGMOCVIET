"""[Thành viên C] UC07 LapHoaDon – ràng buộc liên quan: RB13, RB14, RB16, RB17
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_filter(db, trang_thai):
    raise NotImplementedError("TODO: hoa_don_repo.list_filter")

def get(db, ma_hd):
    raise NotImplementedError("TODO: hoa_don_repo.get")

def find_by_don_hang(db, ma_dh):
    raise NotImplementedError("TODO: hoa_don_repo.find_by_don_hang")

def add(db, hd):
    raise NotImplementedError("TODO: hoa_don_repo.add")
