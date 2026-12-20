"""[Thành viên B] UC02 GhiNhanGoiMon (+ UC03 chuyển phiếu đến bếp) – ràng buộc liên quan: RB2, RB8, RB9, RB10, RB11, RB12, RB16, RB17
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_filter(db, trang_thai):
    raise NotImplementedError("TODO: don_hang_repo.list_filter")

def get(db, ma_dh):
    raise NotImplementedError("TODO: don_hang_repo.get")

def get_chi_tiet(db, ma_ct):
    raise NotImplementedError("TODO: don_hang_repo.get_chi_tiet")

def add(db, don):
    raise NotImplementedError("TODO: don_hang_repo.add")

def save(db):
    raise NotImplementedError("TODO: don_hang_repo.save")

def delete_chi_tiet(db, ct):
    raise NotImplementedError("TODO: don_hang_repo.delete_chi_tiet")
