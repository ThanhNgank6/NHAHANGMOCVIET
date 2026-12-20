"""TẦNG TRUY CẬP DỮ LIỆU – chỉ làm việc với DB, KHÔNG chứa quy tắc nghiệp vụ."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Ban


def list_all(db: Session) -> list[Ban]:
    return list(db.scalars(select(Ban).order_by(Ban.MaBan)))


def get(db: Session, ma_ban: int) -> Ban | None:
    return db.get(Ban, ma_ban)


def find_by_ten_vi_tri(db: Session, ten: str, vi_tri: str) -> Ban | None:
    return db.scalar(select(Ban).where(Ban.TenBan == ten, Ban.ViTri == vi_tri))


def add(db: Session, ban: Ban) -> Ban:
    db.add(ban)
    db.commit()
    db.refresh(ban)
    return ban


def save(db: Session, ban: Ban) -> Ban:
    db.commit()
    db.refresh(ban)
    return ban

# Xóa bàn trống chưa có dữ liệu liên quan
# Thành viên: Phan Lê Mỹ Huyền
def xoa_neu_trong(db, ma_ban):
    from sqlalchemy import delete
    from sqlalchemy.exc import IntegrityError
    from app.constants import BanTT
    from app.models import DatBan, DonHang

    stmt = delete(Ban).where(
        Ban.MaBan == ma_ban,
        Ban.TrangThai == BanTT.TRONG,

        # Không có lịch sử đặt bàn
        ~select(DatBan.MaDB).where(
            DatBan.MaBan == ma_ban
        ).exists(),

        # Không có lịch sử đơn hàng
        ~select(DonHang.MaDH).where(
            DonHang.MaBan == ma_ban
        ).exists()
    )

    try:
        result = db.execute(
            stmt.execution_options(
                synchronize_session=False
            )
        )

        if result.rowcount != 1:
            db.rollback()
            return False

        db.commit()
        return True

    except IntegrityError:
        db.rollback()
        return False