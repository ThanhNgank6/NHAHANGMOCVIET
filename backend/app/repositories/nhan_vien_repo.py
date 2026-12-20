"""UC09 - Quản lý nhân viên.
Tầng truy cập dữ liệu.
Thành viên: Phan Lê Mỹ Huyền.
"""

from sqlalchemy import select

from app.models import NhanVien


# 1. Lấy danh sách tất cả nhân viên
def list_all(db):
    query = select(NhanVien).order_by(
        NhanVien.MaNV
    )

    return list(db.scalars(query))


# 2. Tìm nhân viên theo mã nhân viên
def get(db, ma_nv):
    return db.get(NhanVien, ma_nv)


# 3. Tìm nhân viên theo tên đăng nhập
def find_by_ten_dang_nhap(db, ten):
    query = select(NhanVien).where(
        NhanVien.TenDangNhap == ten
    )

    return db.scalar(query)


# 4. Tìm nhân viên theo số điện thoại
def find_by_sdt(db, sdt):
    query = select(NhanVien).where(
        NhanVien.SDT == sdt
    )

    return db.scalar(query)


# 5. Thêm nhân viên mới
def add(db, nv):
    db.add(nv)

    return save(db, nv)


# 6. Lưu thay đổi thông tin nhân viên
def save(db, nv):
    try:
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(nv)

    return nv