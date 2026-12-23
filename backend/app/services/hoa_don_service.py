"""UC07 LapHoaDon – RB13, RB14, RB16, RB17."""

from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app import config
from app.constants import DonHangTT, HoaDonTT, VaiTro
from app.errors import KhongTimThay, NghiepVuError, TrungLap
from app.models import HoaDon
from app.repositories import don_hang_repo, hoa_don_repo


def danh_sach(db: Session, trang_thai=None):
    """Lấy danh sách hóa đơn, có thể lọc theo trạng thái."""
    if trang_thai is not None and trang_thai not in HoaDonTT.ALL:
        raise NghiepVuError(f"Trạng thái hóa đơn phải thuộc {HoaDonTT.ALL}")
    return hoa_don_repo.list_filter(db, trang_thai)


def chi_tiet(db: Session, ma_hd: int):
    """Lấy chi tiết một hóa đơn."""
    hd = hoa_don_repo.get(db, ma_hd)
    if not hd:
        raise KhongTimThay("Không tìm thấy hóa đơn")
    return hd


def lap(db: Session, ma_dh: int, user):
    """
    Lập hóa đơn cho đơn hàng.

    RB13: Mỗi đơn tối đa một hóa đơn và phải có ít nhất một món.
    RB14: Tính tạm tính, VAT và tổng tiền.
    RB16: Chỉ lập hóa đơn cho đơn đang phục vụ (không lập cho đơn đã hủy/đã thanh toán).
    RB17: Người lập phải là Thu ngân hoặc Quản lý.
    """
    if user.VaiTro not in (VaiTro.THU_NGAN, VaiTro.QUAN_LY):
        raise NghiepVuError("Chỉ Thu ngân hoặc Quản lý được phép lập hóa đơn (RB17)")

    don = don_hang_repo.get(db, ma_dh)
    if not don:
        raise KhongTimThay("Không tìm thấy đơn hàng")

    if hoa_don_repo.find_by_don_hang(db, ma_dh):
        raise TrungLap("Đơn hàng này đã được lập hóa đơn (RB13)")

    if don.TrangThai != DonHangTT.DANG_PHUC_VU:
        raise NghiepVuError(f"Không thể lập hóa đơn cho đơn {don.TrangThai.lower()}")

    if not don.chi_tiet:
        raise NghiepVuError("Không thể lập hóa đơn cho đơn hàng chưa có món (RB13)")

    tam_tinh = sum(
        (Decimal(str(ct.SoLuong)) * Decimal(str(ct.DonGia)) for ct in don.chi_tiet),
        Decimal("0"),
    )
    vat_rate = Decimal(str(config.VAT_RATE))
    thue_vat = (tam_tinh * vat_rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    tong_tien = tam_tinh + thue_vat

    hd = HoaDon(
        MaDH=don.MaDH,
        MaNV=user.MaNV,
        TamTinh=int(tam_tinh),
        ThueSuat=vat_rate * 100,
        ThueVAT=int(thue_vat),
        TongTien=int(tong_tien),
        TrangThai=HoaDonTT.CHUA_TT,
    )

    try:
        hoa_don_repo.add(db, hd)
        don.TrangThai = DonHangTT.CHO_THANH_TOAN
        db.commit()
        db.refresh(hd)
        return hd
    except Exception:
        db.rollback()
        raise
