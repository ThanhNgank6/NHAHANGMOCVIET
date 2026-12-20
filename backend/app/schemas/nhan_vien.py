from pydantic import BaseModel, ConfigDict, Field


class NhanVienIn(BaseModel):
    TenNV: str
    SDT: str = Field(pattern=r"^0\d{9}$")  # RB3
    TenDangNhap: str
    MatKhau: str = Field(min_length=6)
    VaiTro: str  # RB1


class NhanVienOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaNV: int
    TenNV: str
    SDT: str
    TenDangNhap: str
    VaiTro: str
    TrangThaiLamViec: int


class VaiTroIn(BaseModel):
    VaiTro: str
