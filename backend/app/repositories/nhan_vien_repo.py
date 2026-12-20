"""[Thành viên C] UC09 QuanLyNhanVien – ràng buộc liên quan: RB1, RB3, RB17
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_all(db):
    raise NotImplementedError("TODO: nhan_vien_repo.list_all")

def get(db, ma_nv):
    raise NotImplementedError("TODO: nhan_vien_repo.get")

def find_by_ten_dang_nhap(db, ten):
    raise NotImplementedError("TODO: nhan_vien_repo.find_by_ten_dang_nhap")

def find_by_sdt(db, sdt):
    raise NotImplementedError("TODO: nhan_vien_repo.find_by_sdt")

def add(db, nv):
    raise NotImplementedError("TODO: nhan_vien_repo.add")

def save(db, nv):
    raise NotImplementedError("TODO: nhan_vien_repo.save")
