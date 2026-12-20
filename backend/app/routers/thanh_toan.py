"""[Thành viên C] UC06 ThanhToan – Thu ngân/Quản lý."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.thanh_toan import ThanhToanIn, ThanhToanOut
from app.security import require_roles
from app.services import thanh_toan_service as svc

router = APIRouter(prefix="/api/thanh-toan", tags=["Thanh toán (UC06)"])
TN = Depends(require_roles(VaiTro.THU_NGAN))


@router.get("/hoa-don/{ma_hd}", response_model=list[ThanhToanOut])
def danh_sach(ma_hd: int, db: Session = Depends(get_db), _=TN):
    return svc.danh_sach_theo_hoa_don(db, ma_hd)


@router.post("", response_model=ThanhToanOut, status_code=201)
def ghi_nhan(data: ThanhToanIn, db: Session = Depends(get_db), user=TN):
    return svc.ghi_nhan(db, data, user)


@router.patch("/{ma_tt}/xac-nhan", response_model=ThanhToanOut)
def xac_nhan_chuyen_khoan(ma_tt: int, db: Session = Depends(get_db), user=TN):
    return svc.xac_nhan_chuyen_khoan(db, ma_tt, user)
