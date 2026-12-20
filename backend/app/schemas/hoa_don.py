from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HoaDonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaHD: int
    MaDH: int
    NgayLap: datetime
    TamTinh: int
    ThueVAT: int
    TongTien: int
    TrangThai: str
    GhiChuDieuChinh: str | None = None
