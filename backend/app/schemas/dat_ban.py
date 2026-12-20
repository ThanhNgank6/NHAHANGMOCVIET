from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DatBanIn(BaseModel):
    HoTen: str
    SDT: str = Field(pattern=r"^0\d{9}$")  # RB3
    MaBan: int
    NgayGioDen: datetime  # RB16: không ở quá khứ
    SoKhach: int = Field(gt=0)  # RB2, RB5
    YeuCau: str | None = None


class HuyDatBanIn(BaseModel):
    LyDo: str | None = None  # ghi vào DatBan.LyDoHuy


class DatBanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaDB: int
    MaKH: int
    HoTen: str | None = None  # từ KhachHang (thuộc tính của model)
    SDT: str | None = None
    TenBan: str | None = None
    MaBan: int
    NgayGioDen: datetime
    SoKhach: int
    YeuCau: str | None
    TrangThai: str
    LyDoHuy: str | None = None

