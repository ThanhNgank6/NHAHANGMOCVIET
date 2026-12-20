"""[Thành viên B] UC04 TiepNhanPhieuMon + UC05 CapNhatTrangThaiCheBien – nhân viên Bếp."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import VaiTro
from app.database import get_db
from app.schemas.don_hang import CheBienIn, ChiTietOut
from app.security import require_roles
from app.services import bep_service as svc

router = APIRouter(prefix="/api/bep", tags=["Bếp (UC04, UC05)"])
BEP = Depends(require_roles(VaiTro.BEP))


@router.get("/phieu-mon", response_model=list[ChiTietOut])
def danh_sach_phieu(db: Session = Depends(get_db), _=BEP):
    return svc.danh_sach_phieu(db)


@router.patch("/chi-tiet/{ma_ct}/tiep-nhan", response_model=ChiTietOut)
def tiep_nhan(ma_ct: int, db: Session = Depends(get_db), _=BEP):
    return svc.tiep_nhan(db, ma_ct)


@router.patch("/chi-tiet/{ma_ct}/trang-thai", response_model=ChiTietOut)
def cap_nhat(ma_ct: int, data: CheBienIn, db: Session = Depends(get_db), _=BEP):
    return svc.cap_nhat_trang_thai(db, ma_ct, data.TrangThaiCheBien)
