"""UC06 – truy cập dữ liệu thanh toán."""
from sqlalchemy import func, select

from app.constants import ThanhToanTT
from app.models import ThanhToan


def list_theo_hoa_don(db, ma_hd):
    return list(db.scalars(select(ThanhToan).where(ThanhToan.MaHD == ma_hd).order_by(ThanhToan.MaTT)))


def get(db, ma_tt):
    return db.get(ThanhToan, ma_tt)


def tong_thanh_cong(db, ma_hd):
    q = select(func.coalesce(func.sum(ThanhToan.SoTien), 0)).where(
        ThanhToan.MaHD == ma_hd, ThanhToan.TrangThai == ThanhToanTT.THANH_CONG)
    return db.scalar(q)


def add(db, tt):
    db.add(tt)
    db.flush()  # chưa commit: service commit một lần cho cả giao dịch
    return tt


def save(db):
    db.commit()