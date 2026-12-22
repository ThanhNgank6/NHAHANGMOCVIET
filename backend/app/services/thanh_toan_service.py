"""UC06 ThanhToan – RB2, RB7, RB15."""
from app.constants import BanTT, DonHangTT, HoaDonTT, PhuongThuc, ThanhToanTT
from app.errors import KhongTimThay, NghiepVuError
from app.models import ThanhToan
from app.repositories import ban_repo, hoa_don_repo, thanh_toan_repo as repo
from app.services import dat_ban_service


def _hoa_don(db, ma_hd):
    hd = hoa_don_repo.get(db, ma_hd)
    if not hd:
        raise KhongTimThay("Không tìm thấy hóa đơn")
    return hd


def _kiem_tra(db, hd, so_tien):
    if hd.TrangThai == HoaDonTT.DA_TT:  # RB15: không ghi trùng
        raise NghiepVuError("Hóa đơn đã thanh toán, không nhận thêm giao dịch (RB15)", 409)
    con_lai = hd.TongTien - repo.tong_thanh_cong(db, hd.MaHD)
    if not 0 < so_tien <= con_lai:
        raise NghiepVuError(f"Số tiền phải lớn hơn 0 và không vượt số còn lại {con_lai}")


def _hoan_tat(db, hd):
    """RB15 + RB7: đủ tiền thì đóng hóa đơn, đơn hàng và đồng bộ bàn."""
    db.flush()
    if repo.tong_thanh_cong(db, hd.MaHD) < hd.TongTien:
        return
    hd.TrangThai = HoaDonTT.DA_TT
    don = hd.don_hang
    don.TrangThai = DonHangTT.DA_THANH_TOAN
    if don.MaBan is not None:
        db.flush()
        ban_repo.get(db, don.MaBan).TrangThai = BanTT.TRONG
        dat_ban_service._dong_bo(db, don.MaBan)  # còn đơn mở / lượt đặt thì đổi lại


def danh_sach_theo_hoa_don(db, ma_hd):
    _hoa_don(db, ma_hd)
    return repo.list_theo_hoa_don(db, ma_hd)


def ghi_nhan(db, data, user):
    if data.PhuongThuc not in PhuongThuc.ALL:
        raise NghiepVuError("Phương thức thanh toán không hợp lệ")
    hd = _hoa_don(db, data.MaHD)
    _kiem_tra(db, hd, data.SoTien)
    tt = ThanhToan(MaHD=hd.MaHD, PhuongThuc=data.PhuongThuc, SoTien=data.SoTien,
                   TrangThai=ThanhToanTT.CHO_XAC_NHAN)
    if data.PhuongThuc == PhuongThuc.TIEN_MAT:
        if data.TienKhachDua is None or data.TienKhachDua < data.SoTien:
            raise NghiepVuError("Tiền khách đưa chưa đủ (RB2)")
        tt.TienKhachDua = data.TienKhachDua
        tt.TienThua = data.TienKhachDua - data.SoTien
        tt.TrangThai = ThanhToanTT.THANH_CONG
    repo.add(db, tt)
    _hoan_tat(db, hd)
    repo.save(db)
    db.refresh(tt)
    return tt


def xac_nhan_chuyen_khoan(db, ma_tt, user):
    tt = repo.get(db, ma_tt)
    if not tt:
        raise KhongTimThay("Không tìm thấy giao dịch")
    if tt.PhuongThuc != PhuongThuc.CHUYEN_KHOAN or tt.TrangThai != ThanhToanTT.CHO_XAC_NHAN:
        raise NghiepVuError("Chỉ xác nhận giao dịch chuyển khoản đang chờ", 409)
    _kiem_tra(db, tt.hoa_don, tt.SoTien)
    tt.TrangThai = ThanhToanTT.THANH_CONG
    _hoan_tat(db, tt.hoa_don)
    repo.save(db)
    db.refresh(tt)
    return tt