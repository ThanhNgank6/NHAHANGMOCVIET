from sqlalchemy.orm import Session

from app.constants import CheBienTT, DonHangTT, HinhThuc
from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.models import ChiTietDonHang
from app.repositories import bep_repo

def _cho_tra_tien(don) -> bool:
    """RB12: đơn mang đi chưa thanh toán thì bếp chưa được làm."""
    return don.HinhThuc == HinhThuc.MANG_DI and don.TrangThai != DonHangTT.DA_THANH_TOAN


def danh_sach_phieu(db: Session) -> list[ChiTietDonHang]:
    # TODO (ngày 3, RB12): ẩn món của đơn MANG ĐI cho tới khi hóa đơn đã thanh toán.
        return [ct for ct in bep_repo.list_phieu(db) if not _cho_tra_tien(ct.don_hang)]  # RB12

def _lay(db: Session, ma_ctdh: int) -> ChiTietDonHang:
    ct = bep_repo.get_chi_tiet(db, ma_ctdh)
    if not ct:
        raise KhongTimThay("Không tìm thấy phiếu món")
    if ct.don_hang.TrangThai == DonHangTT.DA_HUY:
        raise NghiepVuError("Đơn đã hủy, không thể cập nhật món")
    if _cho_tra_tien(ct.don_hang):
        raise NghiepVuError("Đơn mang đi phải thanh toán trước khi chế biến (RB12)")
    return ct

def tiep_nhan(db: Session, ma_ctdh: int) -> ChiTietDonHang:
    """UC04: tiếp nhận phiếu = chuyển 'Chờ chế biến' -> 'Đang chế biến'."""
    return cap_nhat_trang_thai(db, ma_ctdh, CheBienTT.DANG)


def cap_nhat_trang_thai(db: Session, ma_ctdh: int, trang_thai: str) -> ChiTietDonHang:
    """UC05 – RB6: chỉ đi tiến từng bước Chờ -> Đang -> Hoàn thành -> Đã giao."""
    ct = _lay(db, ma_ctdh)
    if trang_thai not in CheBienTT.ALL:  # RB1
        raise NghiepVuError(f"Trạng thái chế biến phải thuộc {CheBienTT.ALL}")
    hien_tai = CheBienTT.ALL.index(ct.TrangThaiCheBien)
    muon_den = CheBienTT.ALL.index(trang_thai)
    if muon_den != hien_tai + 1:  # RB6
        raise NghiepVuError(f"Không thể chuyển từ \"{ct.TrangThaiCheBien}\" sang \"{trang_thai}\" "
                            "(chỉ được đi tiến từng bước – RB6)")
    ct.TrangThaiCheBien = trang_thai
    return bep_repo.save(db, ct)
