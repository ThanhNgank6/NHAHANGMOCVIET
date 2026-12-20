"""[Thành viên A] UC01 QuanLyDatBan – ràng buộc liên quan: RB2, RB4, RB5, RB6, RB7, RB16
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_filter(db, ngay, trang_thai):
    raise NotImplementedError("TODO: dat_ban_repo.list_filter")

def get(db, ma_dat):
    raise NotImplementedError("TODO: dat_ban_repo.get")

def list_hieu_luc_theo_ban(db, ma_ban):
    raise NotImplementedError("TODO: dat_ban_repo.list_hieu_luc_theo_ban")

def add(db, dat):
    raise NotImplementedError("TODO: dat_ban_repo.add")

def save(db, dat):
    raise NotImplementedError("TODO: dat_ban_repo.save")

def find_or_create_khach_hang(db, ho_ten, sdt):
    raise NotImplementedError("TODO: dat_ban_repo.find_or_create_khach_hang")
