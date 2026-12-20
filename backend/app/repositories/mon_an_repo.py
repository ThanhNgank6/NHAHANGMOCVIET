
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ChiTietDonHang, MonAn, ThucDon


def list_all(db: Session) -> list[MonAn]:
    return list(db.scalars(select(MonAn).order_by(MonAn.MaMon)))


def list_thuc_don(db: Session) -> list[ThucDon]:
    return list(db.scalars(select(ThucDon).order_by(ThucDon.MaTD)))


def get_thuc_don(db: Session, ma_td: int) -> ThucDon | None:
    return db.get(ThucDon, ma_td)

def get(db: Session, ma_mon: int) -> MonAn | None:
    return db.get(MonAn, ma_mon)


def find_by_ten(db: Session, ma_td: int, ten: str) -> MonAn | None:
    """Tìm món theo (MaTD, TenMon) – dùng cho RB3."""
    return db.scalar(select(MonAn).where(MonAn.MaTD == ma_td, MonAn.TenMon == ten))


def da_dung_trong_don(db: Session, ma_mon: int) -> bool:
    """Món đã xuất hiện trong ChiTietDonHang chưa – dùng cho RB18 (ngày 3)."""
    return db.scalar(select(ChiTietDonHang.MaCTDH).where(ChiTietDonHang.MaMon == ma_mon).limit(1)) is not None


def add(db: Session, mon: MonAn) -> MonAn:
    db.add(mon)
    db.commit()
    db.refresh(mon)
    return mon


def save(db: Session, mon: MonAn) -> MonAn:
    db.commit()
    db.refresh(mon)
    return mon


def delete(db: Session, mon: MonAn) -> None:
    db.delete(mon)
    db.commit()
