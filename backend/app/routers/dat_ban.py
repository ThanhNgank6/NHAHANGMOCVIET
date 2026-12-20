"""[Thành viên A] UC01 QuanLyDatBan – Phục vụ/Quản lý."""
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.dat_ban import DatBanIn, DatBanOut, HuyDatBanIn
from app.security import require_roles
from app.services import dat_ban_service as svc

router = APIRouter(prefix="/api/dat-ban", tags=["Đặt bàn (UC01)"])
PV = Depends(require_roles(VaiTro.PHUC_VU))


@router.get("", response_model=list[DatBanOut])
def danh_sach(ngay: date | None = None, trang_thai: str | None = None,
              db: Session = Depends(get_db), _=PV):
    return svc.danh_sach(db, ngay, trang_thai)


@router.post("", response_model=DatBanOut, status_code=201)
def tao(data: DatBanIn, db: Session = Depends(get_db), user=PV):
    return svc.tao(db, data, user)


@router.put("/{ma_db}", response_model=DatBanOut)
def sua(ma_db: int, data: DatBanIn, db: Session = Depends(get_db), _=PV):
    return svc.sua(db, ma_db, data)


@router.patch("/{ma_db}/xac-nhan", response_model=DatBanOut)
def xac_nhan(ma_db: int, db: Session = Depends(get_db), _=PV):
    return svc.xac_nhan(db, ma_db)


@router.patch("/{ma_db}/nhan-ban", response_model=DatBanOut)
def nhan_ban(ma_db: int, db: Session = Depends(get_db), _=PV):
    return svc.nhan_ban(db, ma_db)


@router.patch("/{ma_db}/huy", response_model=DatBanOut)
def huy(ma_db: int, data: HuyDatBanIn | None = None, db: Session = Depends(get_db), _=PV):
    return svc.huy(db, ma_db, data.LyDo if data else None)


@router.patch("/{ma_db}/khong-den", response_model=DatBanOut)
def khong_den(ma_db: int, db: Session = Depends(get_db), _=PV):
    return svc.khong_den(db, ma_db)
