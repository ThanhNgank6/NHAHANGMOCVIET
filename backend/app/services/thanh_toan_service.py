"""[Thành viên C] UC06 ThanhToan – ràng buộc liên quan: RB2, RB15, RB16
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - Tiền mặt: TienKhachDua >= SoTien, TienThua = TienKhachDua - SoTien, TrangThai = Thành công ngay
    - Chuyển khoản: tạo với 'Chờ xác nhận', thu ngân kiểm tra tiền báo có rồi mới xác nhận -> Thành công (RB15)
    - RB15: HoaDon = Đã thanh toán khi tổng SoTien 'Thành công' >= TongTien; khi đó DonHang = Đã thanh toán, Ban = Trống (RB7)
    - RB15: không nhận thêm thanh toán cho hóa đơn đã thanh toán (chống ghi trùng)
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import thanh_toan_repo  # noqa: F401


def danh_sach_theo_hoa_don(db, ma_hd):
    raise NotImplementedError("TODO: thanh_toan_service.danh_sach_theo_hoa_don")

def ghi_nhan(db, data, user):
    raise NotImplementedError("TODO: thanh_toan_service.ghi_nhan")

def xac_nhan_chuyen_khoan(db, ma_tt, user):
    raise NotImplementedError("TODO: thanh_toan_service.xac_nhan_chuyen_khoan")
