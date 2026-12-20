"""[Thành viên C] UC07 LapHoaDon – ràng buộc liên quan: RB13, RB14, RB16, RB17
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - RB13: mỗi đơn tối đa 1 hóa đơn; đơn phải có chi tiết
    - RB14: TamTinh = Σ SoLuong × DonGia; ThueVAT = TamTinh × config.VAT_RATE; TongTien = TamTinh + ThueVAT
    - RB17: người lập là Thu ngân hoặc Quản lý
    - Sau khi lập: DonHang.TrangThai = Chờ thanh toán
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import hoa_don_repo  # noqa: F401


def danh_sach(db, trang_thai=None):
    raise NotImplementedError("TODO: hoa_don_service.danh_sach")

def chi_tiet(db, ma_hd):
    raise NotImplementedError("TODO: hoa_don_service.chi_tiet")

def lap(db, ma_dh, user):
    raise NotImplementedError("TODO: hoa_don_service.lap")
