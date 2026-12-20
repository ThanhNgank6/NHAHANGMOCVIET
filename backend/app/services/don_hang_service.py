
from sqlalchemy.orm import Session

from app.constants import HinhThuc, DonHangTT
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


def tao(db: Session, data, user) -> DonHang:
    """Ngày 1 – tạo đơn cơ bản.
    RB8: đơn phải có >= 1 món; đơn + chi tiết được lưu trong MỘT giao dịch.
    RB10: DonGia của chi tiết = giá hiện hành của món lúc gọi.
    RB17: MaNV = nhân viên đang đăng nhập.
    (Ngày 2 bổ sung: RB9 chỉ gọi món Đang bán; đơn tại bàn đặt bàn = Đang phục vụ.)
    """
    if not data.ChiTiet:  # RB8 (schema cũng chặn bằng min_length=1)
        raise NghiepVuError("Đơn hàng phải có ít nhất một món (RB8)")
    if data.HinhThuc not in HinhThuc.ALL:  # RB1
        raise NghiepVuError(f"Hình thức phải thuộc {HinhThuc.ALL}")

    ma_ban, thong_tin = None, None
    if data.HinhThuc == HinhThuc.TAI_BAN:
        if data.MaBan is None:
            raise NghiepVuError("Đơn tại bàn phải chọn bàn")
        if not ban_repo.get(db, data.MaBan):
            raise KhongTimThay("Không tìm thấy bàn")
        ma_ban = data.MaBan
    else:
        thong_tin = (data.ThongTinNhanMon or "").strip()
        if not thong_tin:
            raise NghiepVuError("Đơn mang đi cần tên và số điện thoại người nhận")

    don = DonHang(MaBan=ma_ban, MaDB=data.MaDB, MaNV=user.MaNV, HinhThuc=data.HinhThuc,
                  TrangThai=DonHangTT.DANG_PHUC_VU, ThongTinNhanMon=thong_tin, GhiChu=data.GhiChu)
    for item in data.ChiTiet:
        mon = mon_an_repo.get(db, item.MaMon)
        if not mon:
            raise KhongTimThay(f"Không tìm thấy món có mã {item.MaMon}")
        don.chi_tiet.append(ChiTietDonHang(MaMon=mon.MaMon, SoLuong=item.SoLuong, DonGia=mon.DonGia,  # RB10
                                           YeuCauRieng=item.YeuCauRieng))
    return don_hang_repo.add(db, don)  # một commit duy nhất (RB8)


def them_mon(db, ma_dh, item):
    raise NotImplementedError("TODO: don_hang_service.them_mon (ngày 2)")

def sua_chi_tiet(db, ma_ctdh, data):
    raise NotImplementedError("TODO: don_hang_service.sua_chi_tiet (ngày 2)")

def xoa_chi_tiet(db, ma_ctdh):
    raise NotImplementedError("TODO: don_hang_service.xoa_chi_tiet (ngày 2)")

def huy(db, ma_dh):
    raise NotImplementedError("TODO: don_hang_service.huy (ngày 2)")
