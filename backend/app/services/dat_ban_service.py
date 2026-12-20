"""[Thành viên A] UC01 QuanLyDatBan – ràng buộc liên quan: RB2, RB4, RB5, RB6, RB7, RB16
    TẦNG NGHIỆP VỤ. Xem services/ban_service.py làm mẫu.

    Gợi ý quy tắc cần cài:
    - RB16: NgayGioDen không nằm trong quá khứ khi tạo mới
    - RB5: SoKhach <= Ban.SucChua
    - RB4: 2 lượt đặt hiệu lực cùng bàn phải cách nhau >= config.THOI_LUONG_SU_DUNG_BAN_GIO
    - RB6: Chờ xác nhận -> Đã xác nhận -> Đã nhận bàn; Hủy từ Chờ xác nhận/Đã xác nhận; Không đến chỉ từ Đã xác nhận và quá config.THOI_GIAN_GIU_BAN_PHUT
    - RB7: nhận bàn -> Ban.TrangThai = Đang phục vụ; hủy/không đến -> Ban = Trống (trừ khi còn lượt/đơn khác hiệu lực)
"""
from sqlalchemy.orm import Session  # noqa: F401

from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.repositories import dat_ban_repo  # noqa: F401


def danh_sach(db, ngay=None, trang_thai=None):
    raise NotImplementedError("TODO: dat_ban_service.danh_sach")

def tao(db, data, user):
    raise NotImplementedError("TODO: dat_ban_service.tao")

def sua(db, ma_db, data):
    raise NotImplementedError("TODO: dat_ban_service.sua")

def xac_nhan(db, ma_db):
    raise NotImplementedError("TODO: dat_ban_service.xac_nhan")

def nhan_ban(db, ma_db):
    raise NotImplementedError("TODO: dat_ban_service.nhan_ban")

def huy(db, ma_db, ly_do=None):  # ly_do ghi vào DatBan.LyDoHuy
    raise NotImplementedError("TODO: dat_ban_service.huy")

def khong_den(db, ma_db):
    raise NotImplementedError("TODO: dat_ban_service.khong_den")
