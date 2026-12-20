"""[Thành viên C] UC07 LapHoaDon – Thu ngân/Quản lý."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.hoa_don import HoaDonOut
from app.security import require_roles
from app.services import hoa_don_service as svc

router = APIRouter(prefix="/api/hoa-don", tags=["Hóa đơn (UC07)"])
TN = Depends(require_roles(VaiTro.THU_NGAN))


@router.get("", response_model=list[HoaDonOut])
def danh_sach(trang_thai: str | None = None, db: Session = Depends(get_db), _=TN):
    return svc.danh_sach(db, trang_thai)


@router.get("/{ma_hd}", response_model=HoaDonOut)
def chi_tiet(ma_hd: int, db: Session = Depends(get_db), _=TN):
    return svc.chi_tiet(db, ma_hd)


@router.post("/don-hang/{ma_dh}", response_model=HoaDonOut, status_code=201)
def lap(ma_dh: int, db: Session = Depends(get_db), user=TN):
    return svc.lap(db, ma_dh, user)
