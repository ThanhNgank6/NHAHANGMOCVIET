from sqlalchemy import CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.constants import VaiTro as VT, in_list
from app.database import Base


class NhanVien(Base):
    __tablename__ = "NhanVien"
    MaNV: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    HoTen: Mapped[str] = mapped_column(String(100), nullable=False)
    SDT: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)  # RB3
    Email: Mapped[str | None] = mapped_column(String(100))
    TenDangNhap: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)  # RB3
    MatKhauHash: Mapped[str] = mapped_column(String(255), nullable=False)
    VaiTro: Mapped[str] = mapped_column(String(20), nullable=False)
    TrangThaiLamViec: Mapped[int] = mapped_column(Integer, default=1)  # 1 đang làm, 0 nghỉ

    __table_args__ = (
        CheckConstraint(in_list("VaiTro", VT.ALL), name="ck_nv_vaitro"),  # RB1
        CheckConstraint("TrangThaiLamViec IN (0, 1)", name="ck_nv_tt"),  # RB1
        CheckConstraint("length(SDT) = 10 AND SDT LIKE '0%'", name="ck_nv_sdt"),  # RB3
    )
