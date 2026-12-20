from pydantic import BaseModel


class DoanhThuRow(BaseModel):
    Nhan: str  # ngày / tháng / ca
    SoHoaDon: int
    TienMat: int
    ChuyenKhoan: int
    TongDoanhThu: int
