"""UC09 - Quản lý nhân viên.
Tầng nghiệp vụ.
Thành viên: Phan Lê Mỹ Huyền.
Ràng buộc: RB1, RB3, RB17, NF03.
"""

from sqlalchemy.exc import IntegrityError

from app.constants import VaiTro
from app.errors import (
    KhongTimThay,
    NghiepVuError,
    TrungLap
)

from app.models import NhanVien
from app.repositories import nhan_vien_repo as repo
from app.security import hash_password


# 1. Lấy danh sách nhân viên
def danh_sach(db):
    return repo.list_all(db)


# Hàm hỗ trợ tìm nhân viên
def _lay(db, ma_nv):
    nv = repo.get(db, ma_nv)

    if nv is None:
        raise KhongTimThay(
            "Không tìm thấy nhân viên"
        )

    return nv


# RB1: Kiểm tra vai trò hợp lệ
def _kiem_tra_vai_tro(vai_tro):
    if vai_tro not in VaiTro.ALL:
        raise NghiepVuError(
            "Vai trò không hợp lệ"
        )


# Bảo đảm còn ít nhất một quản lý hoạt động
def _giu_quan_ly(db, nv, vai_tro_moi):
    if (
        nv.VaiTro != VaiTro.QUAN_LY
        or vai_tro_moi == VaiTro.QUAN_LY
    ):
        return

    if not any(
        x.MaNV != nv.MaNV
        and x.TrangThaiLamViec == 1
        and x.VaiTro == VaiTro.QUAN_LY
        for x in repo.list_all(db)
    ):
        raise NghiepVuError(
            "Cần giữ ít nhất một quản lý đang làm việc"
        )


# Kiểm tra và ghi thông tin nhân viên
def _ghi(db, nv, data):

    ten = data.TenNV.strip()
    login = data.TenDangNhap.strip()

    # Kiểm tra họ tên
    if not 1 <= len(ten) <= 100:
        raise NghiepVuError(
            "Họ tên cần từ 1 đến 100 ký tự"
        )

    # Kiểm tra tên đăng nhập
    if not 1 <= len(login) <= 50:
        raise NghiepVuError(
            "Tên đăng nhập cần từ 1 đến 50 ký tự"
        )

    # Kiểm tra mật khẩu
    if not data.MatKhau.strip():
        raise NghiepVuError(
            "Mật khẩu không được chỉ gồm khoảng trắng"
        )

    # RB1: Kiểm tra vai trò
    _kiem_tra_vai_tro(data.VaiTro)

    # RB3: Kiểm tra trùng tên đăng nhập
    trung = repo.find_by_ten_dang_nhap(
        db,
        login
    )

    if trung and trung.MaNV != nv.MaNV:
        raise TrungLap(
            "Tên đăng nhập đã tồn tại"
        )

    # RB3: Kiểm tra trùng số điện thoại
    trung = repo.find_by_sdt(
        db,
        data.SDT
    )

    if trung and trung.MaNV != nv.MaNV:
        raise TrungLap(
            "Số điện thoại đã tồn tại"
        )

    # Kiểm tra khi sửa nhân viên
    if nv.MaNV is not None:
        _giu_quan_ly(
            db,
            nv,
            data.VaiTro
        )

    # Gán thông tin nhân viên
    nv.TenNV = ten
    nv.SDT = data.SDT
    nv.TenDangNhap = login

    # Băm mật khẩu trước khi lưu
    nv.MatKhau = hash_password(
        data.MatKhau
    )

    nv.VaiTro = data.VaiTro

    # Lưu dữ liệu vào cơ sở dữ liệu
    try:
        if nv.MaNV is None:
            return repo.add(db, nv)

        return repo.save(db, nv)

    except IntegrityError as exc:
        if "UNIQUE constraint failed" in str(exc.orig):
            raise TrungLap(
                "Tên đăng nhập hoặc số điện thoại đã tồn tại"
            ) from exc

        raise


# 2. Thêm nhân viên mới
def them(db, data):
    nv = NhanVien(
        TrangThaiLamViec=1
    )

    return _ghi(db, nv, data)


# 3. Chỉnh sửa thông tin nhân viên
def sua(db, ma_nv, data):
    nv = _lay(db, ma_nv)

    return _ghi(db, nv, data)


# 4. Thay đổi vai trò nhân viên
def doi_vai_tro(db, ma_nv, vai_tro):

    nv = _lay(db, ma_nv)

    _kiem_tra_vai_tro(vai_tro)

    _giu_quan_ly(
        db,
        nv,
        vai_tro
    )

    nv.VaiTro = vai_tro

    return repo.save(db, nv)


# 5. Ghi nhận nhân viên nghỉ việc
def nghi_viec(db, ma_nv):

    nv = _lay(db, ma_nv)

    if nv.TrangThaiLamViec == 0:
        raise NghiepVuError(
            "Nhân viên đã nghỉ việc"
        )

    _giu_quan_ly(db, nv, None)

    # Không xóa nhân viên khỏi cơ sở dữ liệu
    # Giữ lại lịch sử làm việc
    nv.TrangThaiLamViec = 0

    return repo.save(db, nv)