from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import ThanhToan
from app.constants import ThanhToanTT


def danh_sach_theo_hoa_don(db: Session, ma_hd: int):
    """Lấy lịch sử thanh toán của một hóa đơn."""
    q = (
        select(ThanhToan)
        .where(ThanhToan.MaHD == ma_hd)
        .order_by(ThanhToan.NgayTT.desc(), ThanhToan.MaTT.desc())
    )
    return list(db.scalars(q))


def get(db: Session, ma_tt: int):
    """Tìm thanh toán theo mã."""
    return db.get(ThanhToan, ma_tt)


def add(db: Session, thanh_toan: ThanhToan):
    """Thêm thanh toán vào phiên làm việc."""
    db.add(thanh_toan)
    return thanh_toan


def tong_tien_thanh_cong(db: Session, ma_hd: int):
    """Tính tổng số tiền đã thanh toán thành công của hóa đơn."""
    q = select(
        func.coalesce(func.sum(ThanhToan.SoTien), 0)
    ).where(
        ThanhToan.MaHD == ma_hd,
        ThanhToan.TrangThai == ThanhToanTT.THANH_CONG
    )

    return int(db.scalar(q) or 0)