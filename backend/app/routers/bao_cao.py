"""[Thành viên C] UC10 ThongKeBaoCaoDoanhThu – Quản lý."""
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.bao_cao import DoanhThuRow
from app.security import require_roles
from app.services import bao_cao_service as svc

router = APIRouter(prefix="/api/bao-cao", tags=["Báo cáo (UC10)"])


@router.get("/doanh-thu", response_model=list[DoanhThuRow])
def doanh_thu(tu: date, den: date, theo: str = Query("ngay", pattern="^(ngay|thang|ca)$"),
              db: Session = Depends(get_db), _=Depends(require_roles())):
    return svc.doanh_thu(db, tu, den, theo)
