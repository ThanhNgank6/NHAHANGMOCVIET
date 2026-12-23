from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import CheBienTT, DonHangTT, in_list
from app.constants import HinhThuc as HT
from app.database import Base


class DonHang(Base):
    __tablename__ = "DonHang"
    MaDH: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    MaBan: Mapped[int | None] = mapped_column(ForeignKey("Ban.MaBan"))  # null nếu mang đi
    MaDB: Mapped[int | None] = mapped_column(ForeignKey("DatBan.MaDB"))  # đơn tại bàn có thể xuất phát từ lượt đặt bàn
    MaNV: Mapped[int] = mapped_column(ForeignKey("NhanVien.MaNV"), nullable=False)  # RB17
    HinhThuc: Mapped[str] = mapped_column(String(20), nullable=False)
    TrangThai: Mapped[str] = mapped_column(String(20), default=DonHangTT.DANG_PHUC_VU, nullable=False)
    NgayGio: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)  # RB16
    ThongTinNhanMon: Mapped[str | None] = mapped_column(String(255))  # đơn mang đi: tên, SĐT người nhận (BM02)
    GhiChu: Mapped[str | None] = mapped_column(String(255))

    ban = relationship("Ban")
    chi_tiet = relationship("ChiTietDonHang", back_populates="don_hang", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint(in_list("HinhThuc", HT.ALL), name="ck_dh_hinhthuc"),  # RB1
        CheckConstraint(
            "(HinhThuc = 'Tại bàn' AND MaBan IS NOT NULL)"
            " OR (HinhThuc = 'Mang đi' AND MaBan IS NULL AND MaDB IS NULL AND ThongTinNhanMon IS NOT NULL)",
            name="ck_dh_ban_theo_hinhthuc"),
        CheckConstraint(in_list("TrangThai", DonHangTT.ALL), name="ck_dh_tt"),  # RB1
    )


class ChiTietDonHang(Base):
    __tablename__ = "ChiTietDonHang"
    MaCTDH: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    MaDH: Mapped[int] = mapped_column(ForeignKey("DonHang.MaDH"), nullable=False)
    MaMon: Mapped[int] = mapped_column(ForeignKey("MonAn.MaMon"), nullable=False)
    SoLuong: Mapped[int] = mapped_column(Integer, nullable=False)
    DonGia: Mapped[int] = mapped_column(Integer, nullable=False)  # RB10: chốt giá lúc gọi
    YeuCauRieng: Mapped[str | None] = mapped_column(String(255))
    TrangThaiCheBien: Mapped[str] = mapped_column(String(20), default=CheBienTT.CHO, nullable=False)

    don_hang = relationship("DonHang", back_populates="chi_tiet")
    mon_an = relationship("MonAn")

    @property
    def TenBan(self) -> str:  # dùng cho ChiTietOut (màn hình Bếp)
        return self.don_hang.ban.TenBan if self.don_hang.ban else "Mang đi"

    @property
    def NgayGio(self):
        return self.don_hang.NgayGio

    __table_args__ = (
        CheckConstraint("SoLuong > 0", name="ck_ct_soluong"),  # RB2
        CheckConstraint("DonGia > 0", name="ck_ct_dongia"),  # RB2
        CheckConstraint(in_list("TrangThaiCheBien", CheBienTT.ALL), name="ck_ct_tt"),  # RB1
        # RB8, RB9, RB11, RB12 -> services/don_hang_service.py
    )
