from sqlalchemy import CheckConstraint, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.constants import BanTT, in_list
from app.database import Base


class Ban(Base):
    __tablename__ = "Ban"
    MaBan: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    TenBan: Mapped[str] = mapped_column(String(50), nullable=False)
    ViTri: Mapped[str] = mapped_column(String(100), nullable=False)
    SucChua: Mapped[int] = mapped_column(Integer, nullable=False)
    TrangThai: Mapped[str] = mapped_column(String(20), default=BanTT.TRONG, nullable=False)

    __table_args__ = (
        UniqueConstraint("TenBan", "ViTri", name="uq_ban_ten_vitri"),  # RB3
        CheckConstraint("SucChua > 0", name="ck_ban_succhua"),  # RB2
        CheckConstraint(in_list("TrangThai", BanTT.ALL), name="ck_ban_tt"),  # RB1
    )
