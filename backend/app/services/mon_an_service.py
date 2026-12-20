"""[Thành viên B] UC08 QuanLyThucDon – ràng buộc liên quan: RB1, RB2, RB3, RB18
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - RB3: TenMon không trùng trong cùng MaTD
    - RB18: món đã có trong ChiTietDonHang thì KHÔNG xóa, chỉ chuyển sang Ngừng bán
    - RB18: Tạm hết chỉ do Quản lý hoặc Bếp thực hiện
    - RB9/RB10: đổi giá/trạng thái chỉ ảnh hưởng lần gọi sau
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import mon_an_repo  # noqa: F401


def danh_sach(db):
    raise NotImplementedError("TODO: mon_an_service.danh_sach")

def danh_sach_thuc_don(db):
    raise NotImplementedError("TODO: mon_an_service.danh_sach_thuc_don")

def them(db, data):
    raise NotImplementedError("TODO: mon_an_service.them")

def sua(db, ma_mon, data):
    raise NotImplementedError("TODO: mon_an_service.sua")

def doi_trang_thai(db, ma_mon, trang_thai, user):
    raise NotImplementedError("TODO: mon_an_service.doi_trang_thai")

def xoa(db, ma_mon):
    raise NotImplementedError("TODO: mon_an_service.xoa")
