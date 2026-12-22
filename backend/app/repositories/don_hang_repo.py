from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import ChiTietDonHang, DatBan, DonHang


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


def add_chi_tiet(db: Session, ct: ChiTietDonHang) -> ChiTietDonHang:
    db.add(ct)
    db.commit()
    db.refresh(ct)
    return ct


def con_don_dang_phuc_vu(db: Session, ma_ban: int, tru_ma_dh: int) -> bool:
    """Bàn còn đơn Đang phục vụ nào khác (ngoài đơn tru_ma_dh) không – dùng khi hủy đơn."""
    q = select(DonHang.MaDH).where(DonHang.MaBan == ma_ban, DonHang.MaDH != tru_ma_dh,
                                   DonHang.TrangThai == "Đang phục vụ").limit(1)
    return db.scalar(q) is not None


def save(db: Session) -> None:
    db.commit()


def delete_chi_tiet(db: Session, ct: ChiTietDonHang) -> None:
    db.delete(ct)
    db.commit()


def tim_dat_ban_da_nhan(db: Session, ma_ban: int, tu_luc) -> int | None:
    """Lượt đặt Đã nhận bàn gần đây của bàn mà chưa có đơn nào."""
    q = (select(DatBan.MaDB)
         .where(DatBan.MaBan == ma_ban, DatBan.TrangThai == "Đã nhận bàn", DatBan.NgayGioDen >= tu_luc,
                ~select(DonHang.MaDH).where(DonHang.MaDB == DatBan.MaDB).exists())
         .order_by(DatBan.NgayGioDen.desc()).limit(1))
    return db.scalar(q)