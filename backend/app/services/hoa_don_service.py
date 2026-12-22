from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.config import VAT_RATE
from app.constants import HoaDonTT, DonHangTT, VaiTro
from app.errors import KhongTimThay, NghiepVuError, TrungLap
from app.models import HoaDon
from app.repositories import hoa_don_repo, don_hang_repo


def danh_sach(db: Session, trang_thai=None):
    if trang_thai is not None and trang_thai not in HoaDonTT.ALL:
        raise NghiepVuError("Trạng thái hóa đơn không hợp lệ")

    return hoa_don_repo.list_filter(db, trang_thai)


def chi_tiet(db: Session, ma_hd: int):
    hd = hoa_don_repo.get(db, ma_hd)

    if hd is None:
        raise KhongTimThay("Không tìm thấy hóa đơn")

    return hd


def lap(db: Session, ma_dh: int, user):

    if user.VaiTro not in (VaiTro.THU_NGAN, VaiTro.QUAN_LY):
        raise NghiepVuError("Bạn không có quyền lập hóa đơn", 403)

    don = don_hang_repo.get(db, ma_dh)

    if don is None:
        raise KhongTimThay("Không tìm thấy đơn hàng")

    if hoa_don_repo.find_by_don_hang(db, ma_dh):
        raise TrungLap("Đơn hàng này đã được lập hóa đơn")

    if not don.chi_tiet:
        raise NghiepVuError(
            "Đơn hàng phải có ít nhất một món mới được lập hóa đơn"
        )

    tam_tinh = sum(
        ct.SoLuong * ct.DonGia
        for ct in don.chi_tiet
    )

    thue_vat = round(tam_tinh * VAT_RATE)
    tong_tien = tam_tinh + thue_vat

    hd = HoaDon(
        MaDH=ma_dh,
        MaNV=user.MaNV,
        TamTinh=tam_tinh,
        ThueVAT=thue_vat,
        TongTien=tong_tien,
        TrangThai=HoaDonTT.CHUA_TT
    )

    don.TrangThai = DonHangTT.CHO_THANH_TOAN

    try:
        return hoa_don_repo.add(db, hd)
    except IntegrityError:
        raise TrungLap("Đơn hàng này đã được lập hóa đơn")