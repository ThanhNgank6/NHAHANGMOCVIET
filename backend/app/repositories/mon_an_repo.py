"""[Thành viên B] UC08 QuanLyThucDon – ràng buộc liên quan: RB1, RB2, RB3, RB18
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_all(db):
    raise NotImplementedError("TODO: mon_an_repo.list_all")

def list_thuc_don(db):
    raise NotImplementedError("TODO: mon_an_repo.list_thuc_don")

def get(db, ma_mon):
    raise NotImplementedError("TODO: mon_an_repo.get")

def find_by_ten(db, ma_td, ten):
    raise NotImplementedError("TODO: mon_an_repo.find_by_ten")

def da_dung_trong_don(db, ma_mon):
    raise NotImplementedError("TODO: mon_an_repo.da_dung_trong_don")

def add(db, mon):
    raise NotImplementedError("TODO: mon_an_repo.add")

def save(db, mon):
    raise NotImplementedError("TODO: mon_an_repo.save")

def delete(db, mon):
    raise NotImplementedError("TODO: mon_an_repo.delete")
