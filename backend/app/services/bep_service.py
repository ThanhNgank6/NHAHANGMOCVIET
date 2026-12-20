"""[Thành viên B] UC04 TiepNhanPhieuMon + UC05 CapNhatTrangThaiCheBien – ràng buộc liên quan: RB6, RB12
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - Danh sách phiếu = chi tiết 'Chờ chế biến'/'Đang chế biến'; đơn MANG ĐI chỉ hiện khi hóa đơn đã thanh toán (RB12)
    - Tiếp nhận = chuyển 'Chờ chế biến' -> 'Đang chế biến'
    - RB6: chỉ đi tiến Chờ -> Đang -> Hoàn thành -> Đã giao (dùng CheBienTT.ALL để so thứ tự)
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import bep_repo  # noqa: F401


def danh_sach_phieu(db):
    raise NotImplementedError("TODO: bep_service.danh_sach_phieu")

def tiep_nhan(db, ma_ctdh):
    raise NotImplementedError("TODO: bep_service.tiep_nhan")

def cap_nhat_trang_thai(db, ma_ctdh, trang_thai):
    raise NotImplementedError("TODO: bep_service.cap_nhat_trang_thai")
