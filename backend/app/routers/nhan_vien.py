"""[Thành viên C] UC09 QuanLyNhanVien – chỉ Quản lý. Router đã nối sẵn, viết nghiệp vụ trong services/nhan_vien_service.py"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.nhan_vien import NhanVienIn, NhanVienOut, VaiTroIn
from app.security import require_roles
from app.services import nhan_vien_service as svc

router = APIRouter(prefix="/api/nhan-vien", tags=["Nhân viên (UC09)"])


@router.get("", response_model=list[NhanVienOut])
def danh_sach(db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.danh_sach(db)


@router.post("", response_model=NhanVienOut, status_code=201)
def them(data: NhanVienIn, db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.them(db, data)


@router.put("/{ma_nv}", response_model=NhanVienOut)
def sua(ma_nv: int, data: NhanVienIn, db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.sua(db, ma_nv, data)


@router.patch("/{ma_nv}/vai-tro", response_model=NhanVienOut)
def doi_vai_tro(ma_nv: int, data: VaiTroIn, db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.doi_vai_tro(db, ma_nv, data.VaiTro)


@router.patch("/{ma_nv}/nghi-viec", response_model=NhanVienOut)
def nghi_viec(ma_nv: int, db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.nghi_viec(db, ma_nv)
