from sqlalchemy import select
from sqlalchemy.orm import Session

from app.constants import CheBienTT, DonHangTT
from app.models import ChiTietDonHang, DonHang


def list_phieu(db: Session) -> list[ChiTietDonHang]:
    """Phiếu món còn việc cho bếp: chưa giao, đơn chưa hủy; cũ nhất lên trước."""
    q = (select(ChiTietDonHang).join(DonHang, ChiTietDonHang.MaDH == DonHang.MaDH)
         .where(ChiTietDonHang.TrangThaiCheBien != CheBienTT.DA_GIAO, DonHang.TrangThai != DonHangTT.DA_HUY)
         .order_by(ChiTietDonHang.MaCTDH))
    return list(db.scalars(q))


def get_chi_tiet(db: Session, ma_ct: int) -> ChiTietDonHang | None:
    return db.get(ChiTietDonHang, ma_ct)


def save(db: Session, ct: ChiTietDonHang) -> ChiTietDonHang:
    db.commit()
    db.refresh(ct)
    return ct
