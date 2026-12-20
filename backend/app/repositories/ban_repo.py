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
