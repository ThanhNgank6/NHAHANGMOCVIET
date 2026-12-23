from pydantic import BaseModel, ConfigDict, Field, field_validator


class MonAnIn(BaseModel):
    MaTD: int
    TenMon: str = Field(min_length=1, max_length=100)
    DonGia: int = Field(gt=0)  # RB2
    NhomMon: str | None = "Khác"

    @field_validator("NhomMon")
    @classmethod
    def _nhom_mac_dinh(cls, v):
        return (v or "").strip() or "Khác"


class MonAnOut(MonAnIn):
    model_config = ConfigDict(from_attributes=True)
    MaMon: int
    TrangThaiPhucVu: str


class MonTrangThaiIn(BaseModel):
    TrangThaiPhucVu: str
