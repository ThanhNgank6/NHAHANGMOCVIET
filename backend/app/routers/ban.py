"""TẦNG GIAO DIỆN/API – chỉ nhận request, gọi service, trả response. FILE MẪU."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.ban import BanIn, BanOut, BanTrangThaiIn
from app.security import get_current_user, require_roles
from app.services import ban_service

router = APIRouter(prefix="/api/ban", tags=["Bàn"])


@router.get("", response_model=list[BanOut])
def danh_sach(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return ban_service.danh_sach(db)


@router.post("", response_model=BanOut, status_code=201)
def them(data: BanIn, db: Session = Depends(get_db), _=Depends(require_roles())):  # chỉ Quản lý
    return ban_service.them_ban(db, data)


@router.put("/{ma_ban}", response_model=BanOut)
def sua(ma_ban: int, data: BanIn, db: Session = Depends(get_db), _=Depends(require_roles())):
    return ban_service.sua_ban(db, ma_ban, data)


@router.patch("/{ma_ban}/trang-thai", response_model=BanOut)
def doi_trang_thai(ma_ban: int, data: BanTrangThaiIn, db: Session = Depends(get_db),
                   _=Depends(require_roles(VaiTro.PHUC_VU))):
    return ban_service.doi_trang_thai(db, ma_ban, data.TrangThai)

# API xóa bàn - chỉ dành cho Quản lý
# Thành viên: Phan Lê Mỹ Huyền

@router.delete("/{ma_ban}")
def xoa(
    ma_ban: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles())
):
    return ban_service.xoa_ban(db, ma_ban)