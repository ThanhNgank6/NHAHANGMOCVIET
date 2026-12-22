"""UC10 – truy vấn dữ liệu báo cáo."""
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.constants import HoaDonTT
from app.models import HoaDon


def hoa_don_da_thanh_toan(db):
    q = select(HoaDon).options(selectinload(HoaDon.thanh_toan)).where(HoaDon.TrangThai == HoaDonTT.DA_TT)
    return list(db.scalars(q))
