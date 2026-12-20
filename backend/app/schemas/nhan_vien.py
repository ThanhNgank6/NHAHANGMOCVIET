from pydantic import BaseModel, ConfigDict, Field


class NhanVienIn(BaseModel):
    HoTen: str
    SDT: str = Field(pattern=r"^0\d{9}$")  # RB3
    Email: str | None = Field(default=None, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    TenDangNhap: str
    MatKhau: str = Field(min_length=6)
    VaiTro: str  # RB1


class NhanVienOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaNV: int
    HoTen: str
    SDT: str
    Email: str | None
    TenDangNhap: str
    VaiTro: str
    TrangThaiLamViec: int


class VaiTroIn(BaseModel):
    VaiTro: str
