"""[Thành viên B] UC02 GhiNhanGoiMon (Phục vụ/Quản lý). Thu ngân được xem danh sách để lập hóa đơn."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.don_hang import ChiTietIn, ChiTietOut, DonHangIn, DonHangOut, SuaChiTietIn
from app.security import require_roles
from app.services import don_hang_service as svc

router = APIRouter(prefix="/api/don-hang", tags=["Đơn hàng (UC02)"])
PV = Depends(require_roles(VaiTro.PHUC_VU))
XEM = Depends(require_roles(VaiTro.PHUC_VU, VaiTro.THU_NGAN))


@router.get("", response_model=list[DonHangOut])
def danh_sach(trang_thai: str | None = None, db: Session = Depends(get_db), _=XEM):
    return svc.danh_sach(db, trang_thai)


@router.get("/{ma_dh}", response_model=DonHangOut)
def chi_tiet(ma_dh: int, db: Session = Depends(get_db), _=XEM):
    return svc.chi_tiet(db, ma_dh)


@router.post("", response_model=DonHangOut, status_code=201)
def tao(data: DonHangIn, db: Session = Depends(get_db), user=PV):
    return svc.tao(db, data, user)


@router.post("/{ma_dh}/chi-tiet", response_model=ChiTietOut, status_code=201)
def them_mon(ma_dh: int, item: ChiTietIn, db: Session = Depends(get_db), _=PV):
    return svc.them_mon(db, ma_dh, item)


@router.put("/chi-tiet/{ma_ctdh}", response_model=ChiTietOut)
def sua_chi_tiet(ma_ctdh: int, data: SuaChiTietIn, db: Session = Depends(get_db), _=PV):
    return svc.sua_chi_tiet(db, ma_ctdh, data)


@router.delete("/chi-tiet/{ma_ctdh}", status_code=204)
def xoa_chi_tiet(ma_ctdh: int, db: Session = Depends(get_db), _=PV):
    svc.xoa_chi_tiet(db, ma_ctdh)


@router.patch("/{ma_dh}/huy", response_model=DonHangOut)
def huy(ma_dh: int, db: Session = Depends(get_db), _=PV):
    return svc.huy(db, ma_dh)
