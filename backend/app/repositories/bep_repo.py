"""[Thành viên B] UC04 TiepNhanPhieuMon + UC05 CapNhatTrangThaiCheBien – ràng buộc liên quan: RB6, RB12
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy.orm import Session  # noqa: F401


def list_phieu(db):
    raise NotImplementedError("TODO: bep_repo.list_phieu")

def get_chi_tiet(db, ma_ct):
    raise NotImplementedError("TODO: bep_repo.get_chi_tiet")

def save(db):
    raise NotImplementedError("TODO: bep_repo.save")
