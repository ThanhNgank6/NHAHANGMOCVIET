from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants import HoaDonTT, ThanhToanTT, in_list
from app.constants import PhuongThuc as PT
from app.database import Base


class HoaDon(Base):
    __tablename__ = "HoaDon"
    MaHD: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    MaDH: Mapped[int] = mapped_column(ForeignKey("DonHang.MaDH"), unique=True, nullable=False)  # RB13
    MaNV: Mapped[int] = mapped_column(ForeignKey("NhanVien.MaNV"), nullable=False)  # RB17
    NgayLap: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)  # RB16
    TamTinh: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ThueSuat: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)  # phần trăm
    ThueVAT: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    TongTien: Mapped[int] = mapped_column(Integer, nullable=False, default=0)  # RB14
    TrangThai: Mapped[str] = mapped_column(String(20), default=HoaDonTT.CHUA_TT, nullable=False)
    GhiChuDieuChinh: Mapped[str | None] = mapped_column(String(255))  # RB14: nội dung điều chỉnh sau thanh toán

    don_hang = relationship("DonHang")
    thanh_toan = relationship("ThanhToan", back_populates="hoa_don")

    __table_args__ = (
        CheckConstraint("TamTinh >= 0 AND ThueSuat >= 0 AND ThueVAT >= 0 AND TongTien = TamTinh + ThueVAT", name="ck_hd_so"),  # RB2
        CheckConstraint(in_list("TrangThai", HoaDonTT.ALL), name="ck_hd_tt"),  # RB1
    )


class ThanhToan(Base):
    __tablename__ = "ThanhToan"
    MaTT: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    MaHD: Mapped[int] = mapped_column(ForeignKey("HoaDon.MaHD"), nullable=False)
    PhuongThuc: Mapped[str] = mapped_column(String(20), nullable=False)
    SoTien: Mapped[int] = mapped_column(Integer, nullable=False)
    TienKhachDua: Mapped[int | None] = mapped_column(Integer)  # chỉ tiền mặt
    TienThua: Mapped[int | None] = mapped_column(Integer)
    TrangThai: Mapped[str] = mapped_column(String(20), default=ThanhToanTT.CHO_XAC_NHAN, nullable=False)
    MaPBG: Mapped[int | None] = mapped_column(ForeignKey("PhieuBanGiaoCa.MaPBG"))
    NgayTT: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)  # RB16

    hoa_don = relationship("HoaDon", back_populates="thanh_toan")

    __table_args__ = (
        CheckConstraint("SoTien > 0", name="ck_tt_sotien"),  # RB2
        CheckConstraint("TienThua IS NULL OR TienThua >= 0", name="ck_tt_tienthua"),  # RB2
        CheckConstraint(in_list("PhuongThuc", PT.ALL), name="ck_tt_pt"),  # RB1
        CheckConstraint(in_list("TrangThai", ThanhToanTT.ALL), name="ck_tt_trangthai"),  # RB1
        CheckConstraint(
            "(PhuongThuc = 'Tiền mặt' AND TienKhachDua IS NOT NULL AND TienThua IS NOT NULL"
            " AND TienKhachDua >= SoTien AND TienThua = TienKhachDua - SoTien)"
            " OR (PhuongThuc = 'Chuyển khoản' AND TienKhachDua IS NULL AND TienThua IS NULL)",
            name="ck_tt_tien_theo_pt"),
        # RB15: chỉ "Đã thanh toán" khi tổng tiền thành công >= TongTien -> services/thanh_toan_service.py
    )
