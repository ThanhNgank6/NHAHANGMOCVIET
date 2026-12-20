"""[Thành viên B] UC02 GhiNhanGoiMon (+ UC03 chuyển phiếu đến bếp) – ràng buộc liên quan: RB2, RB8, RB9, RB10, RB11, RB12, RB16, RB17
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - RB8: tạo đơn + chi tiết đầu tiên trong 1 giao dịch; đơn phải có >= 1 món
    - RB9: chỉ gọi món MonTT.DANG_BAN
    - RB10: ChiTietDonHang.DonGia = MonAn.DonGia hiện hành, sau đó không đổi
    - RB11: chỉ sửa/xóa chi tiết khi 'Chờ chế biến' và đơn chưa thanh toán
    - Đơn tại bàn cần MaBan (đặt Ban = Đang phục vụ); đơn mang đi cần ThongTinNhanMon (tên, SĐT người nhận)
    - UC03 'chuyển phiếu đến bếp': lưu đơn xong là món 'Chờ chế biến' tự xuất hiện bên Bếp (xem bep_service)
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import don_hang_repo  # noqa: F401


def danh_sach(db, trang_thai=None):
    raise NotImplementedError("TODO: don_hang_service.danh_sach")

def chi_tiet(db, ma_dh):
    raise NotImplementedError("TODO: don_hang_service.chi_tiet")

def tao(db, data, user):
    raise NotImplementedError("TODO: don_hang_service.tao")

def them_mon(db, ma_dh, item):
    raise NotImplementedError("TODO: don_hang_service.them_mon")

def sua_chi_tiet(db, ma_ctdh, data):
    raise NotImplementedError("TODO: don_hang_service.sua_chi_tiet")

def xoa_chi_tiet(db, ma_ctdh):
    raise NotImplementedError("TODO: don_hang_service.xoa_chi_tiet")

def huy(db, ma_dh):
    raise NotImplementedError("TODO: don_hang_service.huy")
