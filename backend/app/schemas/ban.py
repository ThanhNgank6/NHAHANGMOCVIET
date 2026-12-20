from pydantic import BaseModel, ConfigDict, Field


class BanIn(BaseModel):
    TenBan: str = Field(min_length=1, max_length=50)
    ViTri: str = Field(min_length=1, max_length=100)
    SucChua: int = Field(gt=0)  # RB2


class BanOut(BanIn):
    model_config = ConfigDict(from_attributes=True)
    MaBan: int
    TrangThai: str


class BanTrangThaiIn(BaseModel):
    TrangThai: str  # RB1
