from sqlalchemy import CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class KhachHang(Base):
    __tablename__ = "KhachHang"
    MaKH: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    HoTen: Mapped[str] = mapped_column(String(100), nullable=False)
    SDT: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    Email: Mapped[str | None] = mapped_column(String(100))

    __table_args__ = (
        CheckConstraint("length(SDT) = 10 AND SDT NOT GLOB '*[^0-9]*' AND SDT LIKE '0%'", name="ck_kh_sdt"),  # RB3
        CheckConstraint("Email IS NULL OR Email LIKE '%_@_%._%'", name="ck_kh_email"),
    )
