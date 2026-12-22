from sqlalchemy.orm import Session

from app.constants import MonTT, VaiTro
from app.errors import KhongTimThay, NghiepVuError, TrungLap
from app.models import MonAn
from app.repositories import mon_an_repo
from app.schemas.mon_an import MonAnIn


def danh_sach(db: Session) -> list[MonAn]:
    return mon_an_repo.list_all(db)


def danh_sach_thuc_don(db: Session):
    return mon_an_repo.list_thuc_don(db)


def _kiem_tra_thuc_don(db: Session, ma_td: int) -> None:
    if not mon_an_repo.get_thuc_don(db, ma_td):
        raise KhongTimThay("Không tìm thấy thực đơn")


def them(db: Session, data: MonAnIn) -> MonAn:
    _kiem_tra_thuc_don(db, data.MaTD)
    ten = data.TenMon.strip()
    if not ten:
        raise NghiepVuError("Tên món không được để trống")
    if data.DonGia <= 0:  # RB2 (schema đã chặn, kiểm tra lại ở tầng nghiệp vụ)
        raise NghiepVuError("Đơn giá phải lớn hơn 0 (RB2)")
    # RB3: TenMon không trùng trong cùng thực đơn
    if mon_an_repo.find_by_ten(db, data.MaTD, ten):
        raise TrungLap("Món đã tồn tại trong thực đơn (trùng tên món – RB3)")
    mon = MonAn(MaTD=data.MaTD, TenMon=ten, DonGia=data.DonGia, NhomMon=data.NhomMon,
                TrangThaiPhucVu=MonTT.DANG_BAN)
    return mon_an_repo.add(db, mon)


def sua(db: Session, ma_mon: int, data: MonAnIn) -> MonAn:
    mon = mon_an_repo.get(db, ma_mon)
    if not mon:
        raise KhongTimThay("Không tìm thấy món")
    _kiem_tra_thuc_don(db, data.MaTD)
    ten = data.TenMon.strip()
    if not ten:
        raise NghiepVuError("Tên món không được để trống")
    if data.DonGia <= 0:  # RB2
        raise NghiepVuError("Đơn giá phải lớn hơn 0 (RB2)")
    trung = mon_an_repo.find_by_ten(db, data.MaTD, ten)  # RB3 (loại trừ chính món đang sửa)
    if trung and trung.MaMon != ma_mon:
        raise TrungLap("Món đã tồn tại trong thực đơn (trùng tên món – RB3)")
    # RB10: đổi giá chỉ áp dụng cho lần gọi sau, vì ChiTietDonHang.DonGia đã được chốt lúc gọi
    mon.MaTD, mon.TenMon, mon.DonGia, mon.NhomMon = data.MaTD, ten, data.DonGia, data.NhomMon
    return mon_an_repo.save(db, mon)


def doi_trang_thai(db: Session, ma_mon: int, trang_thai: str, user) -> MonAn:
    mon = mon_an_repo.get(db, ma_mon)
    if not mon:
        raise KhongTimThay("Không tìm thấy món")
    if trang_thai not in MonTT.ALL:  # RB1
        raise NghiepVuError(f"Trạng thái món phải thuộc {MonTT.ALL}")
    # RB18: Bếp chỉ được báo món đang bán thành Tạm hết
    if user.VaiTro == VaiTro.BEP and not (mon.TrangThaiPhucVu == MonTT.DANG_BAN and trang_thai == MonTT.TAM_HET):
        raise NghiepVuError("Bếp chỉ được báo Tạm hết", 403)
    mon.TrangThaiPhucVu = trang_thai
    return mon_an_repo.save(db, mon)


def xoa(db: Session, ma_mon: int) -> None:
    mon = mon_an_repo.get(db, ma_mon)
    if not mon:
        raise KhongTimThay("Không tìm thấy món")
    if mon_an_repo.da_dung_trong_don(db, ma_mon):  # RB18: chỉ ngừng bán
        mon.TrangThaiPhucVu = MonTT.NGUNG_BAN
        mon_an_repo.save(db, mon)
    else:
        mon_an_repo.delete(db, mon)