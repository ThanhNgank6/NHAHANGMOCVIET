from datetime import datetime, timedelta

from sqlalchemy.orm import Session
from app.constants import BanTT, CheBienTT, DonHangTT, HinhThuc, MonTT
from app.errors import KhongTimThay, NghiepVuError, TrungLap  # noqa: F401
from app.models import ChiTietDonHang, DonHang
from app.repositories import ban_repo, don_hang_repo, mon_an_repo


def danh_sach(db: Session, trang_thai: str | None = None) -> list[DonHang]:
    if trang_thai is not None and trang_thai not in DonHangTT.ALL:  # RB1
        raise NghiepVuError(f"Trạng thái đơn phải thuộc {DonHangTT.ALL}")
    return don_hang_repo.list_filter(db, trang_thai)


def chi_tiet(db: Session, ma_dh: int) -> DonHang:
    don = don_hang_repo.get(db, ma_dh)
    if not don:
        raise KhongTimThay("Không tìm thấy đơn hàng")
    return don


# ---------- hàm dùng chung ----------
def _mon_dang_ban(db: Session, ma_mon: int):
    """RB9: chỉ cho gọi món đang bán."""
    mon = mon_an_repo.get(db, ma_mon)
    if not mon:
        raise KhongTimThay(f"Không tìm thấy món có mã {ma_mon}")
    if mon.TrangThaiPhucVu != MonTT.DANG_BAN:
        raise NghiepVuError(f"Món \"{mon.TenMon}\" hiện {mon.TrangThaiPhucVu.lower()}, không thể gọi (RB9)")
    return mon


def _don_dang_phuc_vu(don: DonHang) -> None:
    """Chỉ đơn đang phục vụ mới được thêm/sửa/xóa món hoặc hủy (RB11)."""
    if don.TrangThai != DonHangTT.DANG_PHUC_VU:
        raise NghiepVuError(f"Đơn đang ở trạng thái \"{don.TrangThai}\", không thể thay đổi (RB11)")


def _chi_tiet_sua_duoc(db: Session, ma_ctdh: int) -> ChiTietDonHang:
    """RB11: chỉ sửa/xóa chi tiết khi 'Chờ chế biến' và đơn chưa thanh toán."""
    ct = don_hang_repo.get_chi_tiet(db, ma_ctdh)
    if not ct:
        raise KhongTimThay("Không tìm thấy chi tiết đơn hàng")
    _don_dang_phuc_vu(ct.don_hang)
    if ct.TrangThaiCheBien != CheBienTT.CHO:
        raise NghiepVuError(f"Món đã {ct.TrangThaiCheBien.lower()}, không thể sửa hoặc xóa (RB11)")
    return ct


# ---------- tạo đơn ----------
def tao(db: Session, data, user) -> DonHang:
    """RB8: đơn có >= 1 món, đơn + chi tiết + trạng thái bàn lưu trong MỘT giao dịch.
    RB9: chỉ gọi món Đang bán. RB10: DonGia = giá hiện hành của món. RB17: MaNV = người đăng nhập.
    Đơn tại bàn: bàn chuyển sang Đang phục vụ."""
    if not data.ChiTiet:  # RB8 (schema cũng chặn bằng min_length=1)
        raise NghiepVuError("Đơn hàng phải có ít nhất một món (RB8)")
    if data.HinhThuc not in HinhThuc.ALL:  # RB1
        raise NghiepVuError(f"Hình thức phải thuộc {HinhThuc.ALL}")

    ban, ma_ban, thong_tin = None, None, None
    if data.HinhThuc == HinhThuc.TAI_BAN:
        if data.MaBan is None:
            raise NghiepVuError("Đơn tại bàn phải chọn bàn")
        ban = ban_repo.get(db, data.MaBan)
        if not ban:
            raise KhongTimThay("Không tìm thấy bàn")
        ma_ban = ban.MaBan
    else:
        thong_tin = (data.ThongTinNhanMon or "").strip()
        if not thong_tin:
            raise NghiepVuError("Đơn mang đi cần tên và số điện thoại người nhận")
        ma_db = data.MaDB
        if ma_db is None and ma_ban is not None:  # tự gắn lượt đặt vừa nhận bàn
            ma_db = don_hang_repo.tim_dat_ban_da_nhan(db, ma_ban, datetime.now() - timedelta(hours=12))

    don = DonHang(MaBan=ma_ban, MaDB=data.MaDB if ma_ban is not None else None, MaNV=user.MaNV, HinhThuc=data.HinhThuc,
                  TrangThai=DonHangTT.DANG_PHUC_VU, ThongTinNhanMon=thong_tin, GhiChu=data.GhiChu)
    for item in data.ChiTiet:
        mon = _mon_dang_ban(db, item.MaMon)  # RB9
        don.chi_tiet.append(ChiTietDonHang(MaMon=mon.MaMon, SoLuong=item.SoLuong, DonGia=mon.DonGia,  # RB10
                                           YeuCauRieng=item.YeuCauRieng))
    if ban:
        ban.TrangThai = BanTT.DANG_PHUC_VU  # cùng giao dịch với đơn
    return don_hang_repo.add(db, don)


# ---------- thêm / sửa / xóa chi tiết ----------
def them_mon(db: Session, ma_dh: int, item) -> ChiTietDonHang:
    don = chi_tiet(db, ma_dh)
    _don_dang_phuc_vu(don)
    mon = _mon_dang_ban(db, item.MaMon)  # RB9
    ct = ChiTietDonHang(MaDH=don.MaDH, MaMon=mon.MaMon, SoLuong=item.SoLuong, DonGia=mon.DonGia,  # RB10
                        YeuCauRieng=item.YeuCauRieng)
    return don_hang_repo.add_chi_tiet(db, ct)


def sua_chi_tiet(db: Session, ma_ctdh: int, data) -> ChiTietDonHang:
    ct = _chi_tiet_sua_duoc(db, ma_ctdh)  # RB11
    ct.SoLuong = data.SoLuong  # RB2 đã kiểm tra ở schema (> 0); DonGia giữ nguyên (RB10)
    ct.YeuCauRieng = data.YeuCauRieng
    don_hang_repo.save(db)
    db.refresh(ct)
    return ct


def xoa_chi_tiet(db: Session, ma_ctdh: int) -> None:
    ct = _chi_tiet_sua_duoc(db, ma_ctdh)  # RB11
    if len(ct.don_hang.chi_tiet) <= 1:  # RB8: đơn luôn còn ít nhất một món
        raise NghiepVuError("Đơn phải còn ít nhất một món; muốn bỏ hết hãy hủy đơn (RB8)")
    don_hang_repo.delete_chi_tiet(db, ct)


# ---------- hủy đơn ----------
def huy(db: Session, ma_dh: int) -> DonHang:
    """Chỉ hủy đơn đang phục vụ và chưa có món nào bắt đầu chế biến (cùng tinh thần RB11).
    Hủy đơn tại bàn: trả bàn về Trống nếu bàn không còn đơn đang phục vụ khác."""
    don = chi_tiet(db, ma_dh)
    _don_dang_phuc_vu(don)
    if any(c.TrangThaiCheBien != CheBienTT.CHO for c in don.chi_tiet):
        raise NghiepVuError("Đơn đã có món bắt đầu chế biến, không thể hủy")
    don.TrangThai = DonHangTT.DA_HUY
    if don.MaBan is not None and not don_hang_repo.con_don_dang_phuc_vu(db, don.MaBan, don.MaDH):
        ban = ban_repo.get(db, don.MaBan)
        if ban and ban.TrangThai == BanTT.DANG_PHUC_VU:
            ban.TrangThai = BanTT.TRONG
    don_hang_repo.save(db)
    db.refresh(don)
    return don
