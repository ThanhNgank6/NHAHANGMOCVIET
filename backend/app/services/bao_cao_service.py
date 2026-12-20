"""[Thành viên C] UC10 ThongKeBaoCaoDoanhThu – ràng buộc liên quan: RB14, RB15
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - Chỉ tính hóa đơn 'Đã thanh toán'; tách Tiền mặt / Chuyển khoản
    - theo = 'ngay' | 'thang' | 'ca' (ca: sáng < 12h, chiều 12–17h, tối >= 17h – nhóm tự quy ước)
    - tu > den hoặc khoảng ngày không hợp lệ -> NghiepVuError
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import bao_cao_repo  # noqa: F401


def doanh_thu(db, tu, den, theo):
    raise NotImplementedError("TODO: bao_cao_service.doanh_thu")
