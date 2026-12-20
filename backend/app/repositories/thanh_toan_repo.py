"""[Thành viên C] UC06 ThanhToan – ràng buộc liên quan: RB2, RB15, RB16
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_theo_hoa_don(db, ma_hd):
    raise NotImplementedError("TODO: thanh_toan_repo.list_theo_hoa_don")

def get(db, ma_tt):
    raise NotImplementedError("TODO: thanh_toan_repo.get")

def tong_thanh_cong(db, ma_hd):
    raise NotImplementedError("TODO: thanh_toan_repo.tong_thanh_cong")

def add(db, tt):
    raise NotImplementedError("TODO: thanh_toan_repo.add")

def save(db):
    raise NotImplementedError("TODO: thanh_toan_repo.save")
