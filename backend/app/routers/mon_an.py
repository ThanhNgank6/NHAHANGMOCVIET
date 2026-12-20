"""[Thành viên B] UC08 QuanLyThucDon. Xem: ai cũng xem được; sửa: Quản lý (Tạm hết: Quản lý/Bếp)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.mon_an import MonAnIn, MonAnOut, MonTrangThaiIn
from app.security import get_current_user, require_roles
from app.services import mon_an_service as svc

router = APIRouter(prefix="/api/mon-an", tags=["Thực đơn (UC08)"])


@router.get("", response_model=list[MonAnOut])
def danh_sach(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return svc.danh_sach(db)


@router.post("", response_model=MonAnOut, status_code=201)
def them(data: MonAnIn, db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.them(db, data)


@router.put("/{ma_mon}", response_model=MonAnOut)
def sua(ma_mon: int, data: MonAnIn, db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.sua(db, ma_mon, data)


@router.patch("/{ma_mon}/trang-thai", response_model=MonAnOut)
def doi_trang_thai(ma_mon: int, data: MonTrangThaiIn, db: Session = Depends(get_db),
                   user=Depends(require_roles(VaiTro.BEP))):
    return svc.doi_trang_thai(db, ma_mon, data.TrangThaiPhucVu, user)


@router.delete("/{ma_mon}", status_code=204)
def xoa(ma_mon: int, db: Session = Depends(get_db), _=Depends(require_roles())):
    svc.xoa(db, ma_mon)
