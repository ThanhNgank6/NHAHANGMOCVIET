from datetime import datetime, time, timedelta
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import ThanhToan, HoaDon
from app.constants import HoaDonTT, ThanhToanTT

def doanh_thu_theo_ngay(db: Session, tu, den):
    """
    Lấy các giao dịch thanh toán thành công trong khoảng ngày.

    Chỉ tính giao dịch thuộc hóa đơn đã thanh toán.
    Ngày kết thúc được tính trọn ngày.
    """

    bat_dau = datetime.combine(tu, time.min)
    ket_thuc = datetime.combine(den + timedelta(days=1), time.min)

    q = (
        select(ThanhToan, HoaDon)
        .join(HoaDon, ThanhToan.MaHD == HoaDon.MaHD)
        .where(
            ThanhToan.TrangThai == ThanhToanTT.THANH_CONG,
            HoaDon.TrangThai == HoaDonTT.DA_TT,
            ThanhToan.NgayTT >= bat_dau,
            ThanhToan.NgayTT < ket_thuc
        )
        .order_by(ThanhToan.NgayTT)
    )

    return list(db.execute(q).all())