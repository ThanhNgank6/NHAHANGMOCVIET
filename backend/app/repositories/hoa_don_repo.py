from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import HoaDon


def list_filter(db: Session, trang_thai: str | None = None):
    """Lấy danh sách hóa đơn, có thể lọc theo trạng thái."""
    q = select(HoaDon).order_by(HoaDon.MaHD.desc())

    if trang_thai:
        q = q.where(HoaDon.TrangThai == trang_thai)

    return list(db.scalars(q))


def get(db: Session, ma_hd: int):
    """Tìm hóa đơn theo mã hóa đơn."""
    return db.get(HoaDon, ma_hd)


def find_by_don_hang(db: Session, ma_dh: int):
    """Kiểm tra đơn hàng đã được lập hóa đơn chưa."""
    q = select(HoaDon).where(HoaDon.MaDH == ma_dh)
    return db.scalar(q)


def add(db: Session, hd: HoaDon):
    """Thêm hóa đơn vào cơ sở dữ liệu."""
    try:
        db.add(hd)
        db.commit()
        db.refresh(hd)
        return hd
    except Exception:
        db.rollback()
        raise