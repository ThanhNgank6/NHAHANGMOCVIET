"""UC01 - Quản lý đặt bàn.
Tầng nghiệp vụ.
Thành viên: Phan Lê Mỹ Huyền.
Ràng buộc: RB2, RB4, RB5, RB6, RB7, RB16.
"""

from datetime import datetime, timedelta, timezone
from functools import wraps

from app import config
from app.constants import BanTT, DatBanTT as TT
from app.errors import KhongTimThay, NghiepVuError, TrungLap
from app.models import DatBan
from app.repositories import ban_repo
from app.repositories import dat_ban_repo as repo


# Múi giờ Việt Nam
VN = timezone(timedelta(hours=7))

# Các trạng thái được phép sửa và hủy
CHO = (
    TT.CHO_XAC_NHAN,
    TT.DA_XAC_NHAN
)


# Lấy thời gian hiện tại
def _now():
    return datetime.now(VN).replace(tzinfo=None)


# Quản lý giao dịch khi ghi dữ liệu
# Nếu xảy ra lỗi thì hoàn tác các thay đổi
def _ghi(fn):
    @wraps(fn)
    def run(db, *args, **kwargs):
        try:
            repo.khoa_ghi(db)

            dat = fn(db, *args, **kwargs)

            db.commit()

        except Exception:
            db.rollback()
            raise

        db.refresh(dat)

        return dat

    return run


# 1. Lấy danh sách đặt bàn
def danh_sach(db, ngay=None, trang_thai=None):
    if trang_thai and trang_thai not in TT.ALL:
        raise NghiepVuError(
            "Trạng thái đặt bàn không hợp lệ"
        )

    return repo.list_filter(
        db,
        ngay,
        trang_thai
    )


# Hàm hỗ trợ tìm lượt đặt và kiểm tra trạng thái
def _lay(db, ma_db, cho_phep):
    dat = repo.get(db, ma_db)

    if dat is None:
        raise KhongTimThay(
            "Không tìm thấy lượt đặt bàn"
        )

    if dat.TrangThai not in cho_phep:
        raise NghiepVuError(
            f"Không thể thực hiện khi lượt đặt "
            f"ở trạng thái {dat.TrangThai}"
        )

    return dat


# Kiểm tra sức chứa và trùng lịch đặt bàn
def _kiem_tra(db, ma_ban, so_khach, den, bo_qua=None):
    ban = ban_repo.get(db, ma_ban)

    if not ban:
        raise KhongTimThay(
            "Không tìm thấy bàn"
        )

    # RB2 và RB5: Số khách phải hợp lệ
    if not 0 < so_khach <= ban.SucChua:
        raise NghiepVuError(
            f"Số khách phải từ 1 đến {ban.SucChua}"
        )

    # RB4: Kiểm tra khoảng cách giữa hai lượt đặt
    gio = config.THOI_LUONG_SU_DUNG_BAN_GIO

    danh_sach_dat = repo.list_hieu_luc_theo_ban(
        db,
        ma_ban
    )

    for khac in danh_sach_dat:

        # Bỏ qua chính lượt đặt đang được sửa
        if (
            khac.MaDB != bo_qua
            and abs(khac.NgayGioDen - den)
            < timedelta(hours=gio)
        ):
            raise TrungLap(
                f"Trùng lịch, hai lượt cùng bàn "
                f"phải cách nhau ít nhất {gio:g} giờ"
            )

    return ban


# RB7: Đồng bộ trạng thái bàn
def _dong_bo(db, ma_ban):
    ban = ban_repo.get(db, ma_ban)

    # Bàn đang có khách hoặc đơn hàng chưa hoàn tất
    if (
        repo.co_don_mo(db, ma_ban)
        or ban.TrangThai == BanTT.DANG_PHUC_VU
    ):
        ban.TrangThai = BanTT.DANG_PHUC_VU

    # Bàn còn lượt đặt chờ xác nhận hoặc đã xác nhận
    elif any(
        d.TrangThai in CHO
        for d in repo.list_hieu_luc_theo_ban(
            db, ma_ban
        )
    ):
        ban.TrangThai = BanTT.DA_DAT

    # Không còn lượt đặt hoặc đơn đang phục vụ
    else:
        ban.TrangThai = BanTT.TRONG


# Kiểm tra và điền thông tin đặt bàn
def _dien(db, dat, data):
    ten = data.HoTen.strip()

    if not ten or len(ten) > 100:
        raise NghiepVuError(
            "Họ tên cần có từ 1 đến 100 ký tự"
        )

    den = data.NgayGioDen

    # Chuẩn hóa thời gian về múi giờ Việt Nam
    if den.tzinfo:
        den = den.astimezone(VN).replace(tzinfo=None)

    # RB16: Không đặt bàn vào thời gian trong quá khứ
    if den < _now() and den != dat.NgayGioDen:
        raise NghiepVuError(
            "Giờ đến mới không được nằm trong quá khứ"
        )

    # Kiểm tra sức chứa và lịch đặt
    _kiem_tra(
        db,
        data.MaBan,
        data.SoKhach,
        den,
        dat.MaDB
    )

    # Tìm hoặc tạo khách hàng
    kh = repo.find_or_create_khach_hang(
        db,
        ten,
        data.SDT
    )

    # Gán thông tin đặt bàn
    dat.MaKH = kh.MaKH
    dat.MaBan = data.MaBan
    dat.NgayGioDen = den
    dat.SoKhach = data.SoKhach
    dat.YeuCau = data.YeuCau


# 2. Tạo lượt đặt bàn mới
@_ghi
def tao(db, data, user):
    # Router đã kiểm tra quyền của người dùng
    dat = DatBan(
        TrangThai=TT.CHO_XAC_NHAN
    )

    _dien(db, dat, data)

    repo.add(db, dat)

    _dong_bo(db, dat.MaBan)

    return dat


# 3. Chỉnh sửa thông tin đặt bàn
@_ghi
def sua(db, ma_db, data):
    dat = _lay(db, ma_db, CHO)

    # Lưu mã bàn cũ để đồng bộ khi đổi bàn
    cu = dat.MaBan

    _dien(db, dat, data)

    repo.save(db, dat)

    # Cập nhật cả bàn cũ và bàn mới
    for ma in {cu, dat.MaBan}:
        _dong_bo(db, ma)

    return dat


# 4. Xác nhận đặt bàn
@_ghi
def xac_nhan(db, ma_db):
    # RB6: Chỉ xác nhận lượt đang chờ xác nhận
    dat = _lay(
        db,
        ma_db,
        (TT.CHO_XAC_NHAN,)
    )

    _kiem_tra(
        db,
        dat.MaBan,
        dat.SoKhach,
        dat.NgayGioDen,
        ma_db
    )

    dat.TrangThai = TT.DA_XAC_NHAN

    repo.save(db, dat)

    _dong_bo(db, dat.MaBan)

    return dat


# 5. Khách đến nhận bàn
@_ghi
def nhan_ban(db, ma_db):
    # RB6: Chỉ nhận bàn khi đã xác nhận
    dat = _lay(
        db,
        ma_db,
        (TT.DA_XAC_NHAN,)
    )

    ban = _kiem_tra(
        db,
        dat.MaBan,
        dat.SoKhach,
        dat.NgayGioDen,
        ma_db
    )

    # RB7: Không nhận thêm khách khi bàn đang phục vụ
    if (
        ban.TrangThai == BanTT.DANG_PHUC_VU
        or repo.co_don_mo(db, dat.MaBan)
    ):
        raise NghiepVuError(
            "Bàn đang phục vụ khách khác"
        )

    dat.TrangThai = TT.DA_NHAN_BAN

    ban.TrangThai = BanTT.DANG_PHUC_VU

    return repo.save(db, dat)


# 6. Hủy đặt bàn
@_ghi
def huy(db, ma_db, ly_do=None):
    # Chỉ hủy khi đang chờ hoặc đã xác nhận
    dat = _lay(db, ma_db, CHO)

    dat.TrangThai = TT.DA_HUY

    # Lưu lý do hủy
    dat.LyDoHuy = (ly_do or "").strip() or None

    repo.save(db, dat)

    # Kiểm tra trước khi giải phóng bàn
    _dong_bo(db, dat.MaBan)

    return dat


# 7. Ghi nhận khách không đến
@_ghi
def khong_den(db, ma_db):
    # RB6: Chỉ áp dụng cho lượt đã xác nhận
    dat = _lay(
        db,
        ma_db,
        (TT.DA_XAC_NHAN,)
    )

    # Lấy thời gian giữ bàn từ cấu hình
    thoi_gian_giu = timedelta(
        minutes=config.THOI_GIAN_GIU_BAN_PHUT
    )

    if _now() <= dat.NgayGioDen + thoi_gian_giu:
        raise NghiepVuError(
            "Chưa quá thời gian giữ bàn"
        )

    dat.TrangThai = TT.KHONG_DEN

    repo.save(db, dat)

    _dong_bo(db, dat.MaBan)

    return dat