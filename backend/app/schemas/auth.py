from pydantic import BaseModel, ConfigDict


class LoginIn(BaseModel):
    TenDangNhap: str
    MatKhau: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    MaNV: int
    HoTen: str
    VaiTro: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
