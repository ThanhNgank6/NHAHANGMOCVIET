from sqlalchemy.orm import Session
from app.constants import (
    BanTT,
    DonHangTT,
    HoaDonTT,
    PhuongThuc,
    ThanhToanTT
)
from app.errors import KhongTimThay, NghiepVuError, TrungLap
from app.models import HoaDon, ThanhToan, DonHang, Ban
from app.repositories import thanh_toan_repo

def danh_sach_theo_hoa_don(db: Session, ma_hd: int):
    """Lấy lịch sử thanh toán theo hóa đơn."""

    hd = db.get(HoaDon, ma_hd)

    if hd is None:
        raise KhongTimThay("Không tìm thấy hóa đơn")

    return thanh_toan_repo.danh_sach_theo_hoa_don(db, ma_hd)


def _cap_nhat_trang_thai_sau_thanh_toan(db: Session, hd: HoaDon):
    """
    Nếu tổng thanh toán thành công đủ tiền hóa đơn:
    - Hóa đơn chuyển sang Đã thanh toán.
    - Đơn hàng chuyển sang Đã thanh toán.
    - Bàn chuyển về Trống nếu là đơn tại bàn.
    """

    tong_da_thanh_toan = thanh_toan_repo.tong_tien_thanh_cong(
        db, hd.MaHD
    )

    if tong_da_thanh_toan >= hd.TongTien:
        hd.TrangThai = HoaDonTT.DA_TT

        don = db.get(DonHang, hd.MaDH)

        if don is not None:
            don.TrangThai = DonHangTT.DA_THANH_TOAN

            if don.MaBan is not None:
                ban = db.get(Ban, don.MaBan)

                if ban is not None:
                    ban.TrangThai = BanTT.TRONG


def ghi_nhan(db: Session, data, user):
    """Ghi nhận thanh toán tiền mặt hoặc chuyển khoản."""

    if data.PhuongThuc not in PhuongThuc.ALL:
        raise NghiepVuError("Phương thức thanh toán không hợp lệ")

    hd = db.get(HoaDon, data.MaHD)

    if hd is None:
        raise KhongTimThay("Không tìm thấy hóa đơn")

    if hd.TrangThai == HoaDonTT.DA_TT:
        raise TrungLap("Hóa đơn này đã được thanh toán")

    tong_da_thanh_toan = thanh_toan_repo.tong_tien_thanh_cong(
        db, hd.MaHD
    )

    so_tien_con_lai = hd.TongTien - tong_da_thanh_toan

    if data.SoTien > so_tien_con_lai:
        raise NghiepVuError(
            "Số tiền thanh toán vượt quá số tiền hóa đơn còn phải trả"
        )

    tien_khach_dua = None
    tien_thua = None

    if data.PhuongThuc == PhuongThuc.TIEN_MAT:

        if data.TienKhachDua is None:
            raise NghiepVuError(
                "Vui lòng nhập số tiền khách đưa"
            )

        if data.TienKhachDua < data.SoTien:
            raise NghiepVuError(
                "Tiền khách đưa không đủ để thanh toán"
            )

        tien_khach_dua = data.TienKhachDua
        tien_thua = data.TienKhachDua - data.SoTien

        trang_thai = ThanhToanTT.THANH_CONG

    else:
        # Chuyển khoản phải chờ thu ngân xác nhận.
        trang_thai = ThanhToanTT.CHO_XAC_NHAN

    tt = ThanhToan(
        MaHD=data.MaHD,
        PhuongThuc=data.PhuongThuc,
        SoTien=data.SoTien,
        TienKhachDua=tien_khach_dua,
        TienThua=tien_thua,
        TrangThai=trang_thai
    )

    try:
        thanh_toan_repo.add(db, tt)

        # Lấy mã thanh toán để có thể tính tổng tiền.
        db.flush()

        if trang_thai == ThanhToanTT.THANH_CONG:
            _cap_nhat_trang_thai_sau_thanh_toan(db, hd)

        db.commit()
        db.refresh(tt)

        return tt

    except Exception:
        db.rollback()
        raise


def xac_nhan_chuyen_khoan(db: Session, ma_tt: int, user):
    """Thu ngân xác nhận một giao dịch chuyển khoản."""

    tt = thanh_toan_repo.get(db, ma_tt)

    if tt is None:
        raise KhongTimThay("Không tìm thấy giao dịch thanh toán")

    if tt.PhuongThuc != PhuongThuc.CHUYEN_KHOAN:
        raise NghiepVuError(
            "Chỉ được xác nhận giao dịch chuyển khoản"
        )

    if tt.TrangThai == ThanhToanTT.THANH_CONG:
        raise TrungLap("Giao dịch này đã được xác nhận")

    hd = db.get(HoaDon, tt.MaHD)

    if hd is None:
        raise KhongTimThay("Không tìm thấy hóa đơn")

    if hd.TrangThai == HoaDonTT.DA_TT:
        raise TrungLap("Hóa đơn này đã được thanh toán")

    tong_da_thanh_toan = thanh_toan_repo.tong_tien_thanh_cong(
        db, hd.MaHD
    )

    if tt.SoTien > hd.TongTien - tong_da_thanh_toan:
        raise NghiepVuError(
            "Số tiền giao dịch vượt quá số tiền hóa đơn còn phải trả"
        )

    try:
        tt.TrangThai = ThanhToanTT.THANH_CONG

        db.flush()

        _cap_nhat_trang_thai_sau_thanh_toan(db, hd)

        db.commit()
        db.refresh(tt)

        return tt

    except Exception:
        db.rollback()
        raise