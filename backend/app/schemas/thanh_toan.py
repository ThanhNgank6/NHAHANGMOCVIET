from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ThanhToanIn(BaseModel):
    MaHD: int
    PhuongThuc: str  # "Tiền mặt" | "Chuyển khoản"
    SoTien: int = Field(gt=0)  # RB2
    TienKhachDua: int | None = None  # tiền mặt: >= SoTien
    MaGiaoDich: str | None = None  # chuyển khoản


class ThanhToanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaTT: int
    MaHD: int
    PhuongThuc: str
    SoTien: int
    TienKhachDua: int | None
    TienThua: int | None
    TrangThai: str
    NgayTT: datetime
