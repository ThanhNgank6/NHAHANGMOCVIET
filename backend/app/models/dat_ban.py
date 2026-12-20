from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import DatBanTT, in_list
from app.database import Base


class DatBan(Base):
    __tablename__ = "DatBan"
    MaDat: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    MaKH: Mapped[int] = mapped_column(ForeignKey("KhachHang.MaKH"), nullable=False)
    MaBan: Mapped[int] = mapped_column(ForeignKey("Ban.MaBan"), nullable=False)
    MaNV: Mapped[int | None] = mapped_column(ForeignKey("NhanVien.MaNV"))
    NgayGioDen: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    SoKhach: Mapped[int] = mapped_column(Integer, nullable=False)
    YeuCau: Mapped[str | None] = mapped_column(String(255))
    TrangThai: Mapped[str] = mapped_column(String(20), default=DatBanTT.CHO_XAC_NHAN, nullable=False)
    NgayTao: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    khach_hang = relationship("KhachHang")
    ban = relationship("Ban")

    @property
    def HoTen(self):
        return self.khach_hang.HoTen if self.khach_hang else None

    @property
    def SDT(self):
        return self.khach_hang.SDT if self.khach_hang else None

    @property
    def TenBan(self):
        return self.ban.TenBan if self.ban else None

    __table_args__ = (
        CheckConstraint("SoKhach > 0", name="ck_datban_sokhach"),  # RB2
        CheckConstraint(in_list("TrangThai", DatBanTT.ALL), name="ck_datban_tt"),  # RB1
        # RB4, RB5, RB6, RB7, RB16: kiểm tra trong services/dat_ban_service.py
    )
