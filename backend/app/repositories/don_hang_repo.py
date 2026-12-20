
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
"""[Thành viên B] UC02 GhiNhanGoiMon (+ UC03 chuyển phiếu đến bếp) – ràng buộc liên quan: RB2, RB8, RB9, RB10, RB11, RB12, RB16, RB17
    TẦNG TRUY CẬP DỮ LIỆU: chỉ truy vấn/ghi DB. Xem repositories/ban_repo.py làm mẫu.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import ChiTietDonHang, DonHang


def list_filter(db: Session, trang_thai: str | None) -> list[DonHang]:
    q = select(DonHang).options(selectinload(DonHang.chi_tiet)).order_by(DonHang.MaDH.desc())
    if trang_thai:
        q = q.where(DonHang.TrangThai == trang_thai)
    return list(db.scalars(q))


def get(db: Session, ma_dh: int) -> DonHang | None:
    return db.get(DonHang, ma_dh)


def get_chi_tiet(db: Session, ma_ct: int) -> ChiTietDonHang | None:
    return db.get(ChiTietDonHang, ma_ct)


def add(db: Session, don: DonHang) -> DonHang:
    """Lưu đơn cùng toàn bộ chi tiết trong MỘT giao dịch (RB8): một commit duy nhất, lỗi thì rollback cả đơn."""
    try:
        db.add(don)
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(don)
    return don


def save(db: Session) -> None:
    db.commit()


def delete_chi_tiet(db: Session, ct: ChiTietDonHang) -> None:
    db.delete(ct)
    db.commit()
