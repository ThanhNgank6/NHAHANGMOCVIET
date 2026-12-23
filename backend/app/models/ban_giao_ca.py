"""Phiếu bàn giao ca và lịch sử thao tác (mới có bảng, chưa có chức năng sử dụng)."""
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PhieuBanGiaoCa(Base):
    __tablename__ = "PhieuBanGiaoCa"
    MaPBG: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    NgayCa: Mapped[date] = mapped_column(Date, nullable=False)
    TienDauCa: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    TongTienMat: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    TongChuyenKhoan: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    TienHoan: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    ChenhLech: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")  # có thể âm
    LyDoChenhLech: Mapped[str | None] = mapped_column(String(255))
    ViecConDo: Mapped[str | None] = mapped_column(String(500))
    MaNVGiao: Mapped[int] = mapped_column(ForeignKey("NhanVien.MaNV"), nullable=False)
    MaNVNhan: Mapped[int] = mapped_column(ForeignKey("NhanVien.MaNV"), nullable=False)

    __table_args__ = (
        CheckConstraint("MaNVGiao <> MaNVNhan", name="ck_pbg_nhanvien"),
        CheckConstraint("TienDauCa >= 0 AND TongTienMat >= 0 AND TongChuyenKhoan >= 0 AND TienHoan >= 0",
                        name="ck_pbg_tien"),
    )


class LichSuThaoTac(Base):
    __tablename__ = "LichSuThaoTac"
    MaLS: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ThoiDiem: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
    LoaiThaoTac: Mapped[str] = mapped_column(String(20), nullable=False)
    NoiDung: Mapped[str] = mapped_column(String(500), nullable=False)
    LyDo: Mapped[str] = mapped_column(String(255), nullable=False)
    SoTienHoan: Mapped[int | None] = mapped_column(Integer)
    MaNV: Mapped[int] = mapped_column(ForeignKey("NhanVien.MaNV"), nullable=False)
    MaNguoiPheDuyet: Mapped[int | None] = mapped_column(ForeignKey("NhanVien.MaNV"))
    MaDH: Mapped[int | None] = mapped_column(ForeignKey("DonHang.MaDH"))

    __table_args__ = (
        CheckConstraint("LoaiThaoTac IN ('Sửa', 'Hủy', 'Hoàn tiền')", name="ck_ls_loai"),
        CheckConstraint("LoaiThaoTac <> 'Hoàn tiền' OR (MaNguoiPheDuyet IS NOT NULL"
                        " AND SoTienHoan IS NOT NULL AND SoTienHoan > 0)", name="ck_ls_hoan"),
    )
