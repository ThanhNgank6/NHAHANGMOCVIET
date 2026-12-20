"""UC01 - Quản lý đặt bàn.
Tầng truy cập dữ liệu.
Thành viên: Phan Lê Mỹ Huyền.
"""

from datetime import datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.constants import DatBanTT, DonHangTT
from app.models import DatBan, DonHang, KhachHang


# Khóa ghi để tránh hai yêu cầu đặt bàn đồng thời
def khoa_ghi(db):
    conn = db.connection()

    if (
        conn.dialect.name == "sqlite"
        and not conn.connection.driver_connection.in_transaction
    ):
        conn.exec_driver_sql("BEGIN IMMEDIATE")


# 1. Lấy danh sách đặt bàn theo ngày và trạng thái
def list_filter(db, ngay=None, trang_thai=None):
    query = select(DatBan).options(
        joinedload(DatBan.khach_hang),
        joinedload(DatBan.ban)
    )

    if ngay is not None:
        start = datetime.combine(ngay, time.min)

        query = query.where(
            DatBan.NgayGioDen >= start,
            DatBan.NgayGioDen < start + timedelta(days=1)
        )

    if trang_thai:
        query = query.where(
            DatBan.TrangThai == trang_thai
        )

    query = query.order_by(
        DatBan.NgayGioDen,
        DatBan.MaDB
    )

    return list(db.scalars(query))


# 2. Tìm lượt đặt bàn theo mã đặt bàn
def get(db, ma_dat):
    return db.get(
        DatBan,
        ma_dat,
        populate_existing=True
    )


# 3. Lấy danh sách lượt đặt còn hiệu lực của một bàn
# Phục vụ kiểm tra trùng lịch RB4
def list_hieu_luc_theo_ban(db, ma_ban):
    query = select(DatBan).where(
        DatBan.MaBan == ma_ban,
        DatBan.TrangThai.in_(DatBanTT.HIEU_LUC)
    )

    return list(db.scalars(query))


# Kiểm tra bàn có đơn hàng chưa hoàn tất hay không
# Phục vụ đồng bộ trạng thái bàn RB7
def co_don_mo(db, ma_ban):
    query = select(DonHang.MaDH).where(
        DonHang.MaBan == ma_ban,
        DonHang.TrangThai.in_(
            (
                DonHangTT.DANG_PHUC_VU,
                DonHangTT.CHO_THANH_TOAN
            )
        )
    ).limit(1)

    return db.scalar(query) is not None


# 4. Thêm lượt đặt bàn mới
def add(db, dat):
    db.add(dat)
    db.flush()

    return dat


# 5. Lưu thay đổi thông tin đặt bàn
def save(db, dat):
    db.flush()

    return dat


# 6. Tìm khách hàng hoặc tạo khách hàng mới
def find_or_create_khach_hang(db, ho_ten, sdt):
    query = select(KhachHang).where(
        KhachHang.SDT == sdt,
        KhachHang.HoTen == ho_ten
    ).order_by(KhachHang.MaKH)

    kh = db.scalar(query)

    # Nếu chưa tồn tại thì tạo khách hàng mới
    if kh is None:
        kh = KhachHang(
            HoTen=ho_ten,
            SDT=sdt
        )

        db.add(kh)
        db.flush()

    return kh