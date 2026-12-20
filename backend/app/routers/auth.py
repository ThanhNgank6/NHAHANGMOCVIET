from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import NhanVien
from app.schemas.auth import LoginIn, TokenOut, UserOut
from app.security import create_token, get_current_user, verify_password

router = APIRouter(prefix="/api/auth", tags=["Đăng nhập"])


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    nv = db.scalar(select(NhanVien).where(NhanVien.TenDangNhap == data.TenDangNhap))
    if not nv or nv.TrangThaiLamViec != 1 or not verify_password(data.MatKhau, nv.MatKhauHash):
        raise HTTPException(401, "Sai tên đăng nhập hoặc mật khẩu")
    return TokenOut(access_token=create_token(nv), user=UserOut.model_validate(nv))


@router.get("/me", response_model=UserOut)
def me(user: NhanVien = Depends(get_current_user)):
    return user
