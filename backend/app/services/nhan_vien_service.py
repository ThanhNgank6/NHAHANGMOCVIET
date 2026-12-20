"""[Thành viên C] UC09 QuanLyNhanVien – ràng buộc liên quan: RB1, RB3, RB17
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - RB3: SDT và TenDangNhap duy nhất; SDT 10 số bắt đầu 0; email đúng định dạng
    - Băm mật khẩu bằng app.security.hash_password
    - RB1: VaiTro thuộc VaiTro.ALL; không xóa nhân viên – chỉ đặt TrangThaiLamViec = 0
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import nhan_vien_repo  # noqa: F401


def danh_sach(db):
    raise NotImplementedError("TODO: nhan_vien_service.danh_sach")

def them(db, data):
    raise NotImplementedError("TODO: nhan_vien_service.them")

def sua(db, ma_nv, data):
    raise NotImplementedError("TODO: nhan_vien_service.sua")

def doi_vai_tro(db, ma_nv, vai_tro):
    raise NotImplementedError("TODO: nhan_vien_service.doi_vai_tro")

def nghi_viec(db, ma_nv):
    raise NotImplementedError("TODO: nhan_vien_service.nghi_viec")
