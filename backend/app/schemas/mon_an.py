from pydantic import BaseModel, ConfigDict, Field


class MonAnIn(BaseModel):
    MaTD: int
    TenMon: str = Field(min_length=1, max_length=100)
    DonGia: int = Field(gt=0)  # RB2
    NhomMon: str | None = None


class MonAnOut(MonAnIn):
    model_config = ConfigDict(from_attributes=True)
    MaMon: int
    TrangThaiPhucVu: str


class MonTrangThaiIn(BaseModel):
    TrangThaiPhucVu: str
