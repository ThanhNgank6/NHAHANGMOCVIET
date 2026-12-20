from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChiTietIn(BaseModel):
    MaMon: int
    SoLuong: int = Field(gt=0)  # RB2
    YeuCauRieng: str | None = None


class DonHangIn(BaseModel):
    HinhThuc: str  # "Tại bàn" | "Mang đi"
    MaBan: int | None = None  # bắt buộc nếu tại bàn
    ThongTinNhanMon: str | None = None  # bắt buộc nếu mang đi: "Tên – SĐT"
    GhiChu: str | None = None
    MaDB: int | None = None  # đơn tại bàn của khách đã đặt trước
    ChiTiet: list[ChiTietIn] = Field(min_length=1)  # RB8: ít nhất 1 món


class ChiTietOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaCTDH: int
    MaDH: int | None = None  # giao diện Bếp cần biết phiếu thuộc đơn nào
    TenBan: str | None = None  # "Bàn 01" hoặc "Mang đi" (thuộc tính của model)
    NgayGio: datetime | None = None  # giờ tạo đơn
    MaMon: int
    SoLuong: int
    DonGia: int
    YeuCauRieng: str | None
    TrangThaiCheBien: str


class DonHangOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaDH: int
    MaBan: int | None
    HinhThuc: str
    TrangThai: str
    NgayGio: datetime
    MaDB: int | None = None
    ThongTinNhanMon: str | None = None
    GhiChu: str | None = None
    chi_tiet: list[ChiTietOut] = []


class CheBienIn(BaseModel):
    TrangThaiCheBien: str  # RB6: chỉ đi tiến


class SuaChiTietIn(BaseModel):
    SoLuong: int = Field(gt=0)
    YeuCauRieng: str | None = None
