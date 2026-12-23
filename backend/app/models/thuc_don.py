from datetime import date

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import MonTT, in_list
from app.database import Base


class ThucDon(Base):
    __tablename__ = "ThucDon"
    MaTD: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    TenTD: Mapped[str] = mapped_column(String(100), nullable=False)
    NgayApDung: Mapped[date] = mapped_column(Date, default=date.today)


class MonAn(Base):
    __tablename__ = "MonAn"
    MaMon: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    MaTD: Mapped[int] = mapped_column(ForeignKey("ThucDon.MaTD"), nullable=False)
    TenMon: Mapped[str] = mapped_column(String(100), nullable=False)
    DonGia: Mapped[int] = mapped_column(Integer, nullable=False)  # đơn vị: đồng
    TrangThaiPhucVu: Mapped[str] = mapped_column(String(20), default=MonTT.DANG_BAN, nullable=False)
    NhomMon: Mapped[str] = mapped_column(String(50), default="Khác", nullable=False)

    thuc_don = relationship("ThucDon")

    __table_args__ = (
        UniqueConstraint("MaTD", "TenMon", name="uq_monan_ten_td"),  # RB3
        CheckConstraint("DonGia > 0", name="ck_monan_dongia"),  # RB2
        CheckConstraint(in_list("TrangThaiPhucVu", MonTT.ALL), name="ck_monan_tt"),  # RB1
        # RB18: không xóa món đã có trong ChiTietDonHang -> services/mon_an_service.py
    )
