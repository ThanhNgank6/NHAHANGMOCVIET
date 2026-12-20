"""Miền giá trị – khớp Bảng 37 (RB1) trong Chương 3.2.2."""


def in_list(col: str, values) -> str:
    """Sinh biểu thức CHECK ... IN (...) cho SQL."""
    items = ", ".join("'" + v + "'" for v in values)
    return f"{col} IN ({items})"


class DatBanTT:
    CHO_XAC_NHAN = "Chờ xác nhận"
    DA_XAC_NHAN = "Đã xác nhận"
    DA_NHAN_BAN = "Đã nhận bàn"
    DA_HUY = "Đã hủy"
    KHONG_DEN = "Không đến"
    ALL = (CHO_XAC_NHAN, DA_XAC_NHAN, DA_NHAN_BAN, DA_HUY, KHONG_DEN)
    HIEU_LUC = (CHO_XAC_NHAN, DA_XAC_NHAN, DA_NHAN_BAN)  # dùng cho RB4


class BanTT:
    TRONG = "Trống"
    DA_DAT = "Đã đặt"
    DANG_PHUC_VU = "Đang phục vụ"
    ALL = (TRONG, DA_DAT, DANG_PHUC_VU)


class HinhThuc:
    TAI_BAN = "Tại bàn"
    MANG_DI = "Mang đi"
    ALL = (TAI_BAN, MANG_DI)


class DonHangTT:
    DANG_PHUC_VU = "Đang phục vụ"
    CHO_THANH_TOAN = "Chờ thanh toán"
    DA_THANH_TOAN = "Đã thanh toán"
    DA_HUY = "Đã hủy"
    ALL = (DANG_PHUC_VU, CHO_THANH_TOAN, DA_THANH_TOAN, DA_HUY)


class CheBienTT:
    CHO = "Chờ chế biến"
    DANG = "Đang chế biến"
    HOAN_THANH = "Hoàn thành"
    DA_GIAO = "Đã giao"
    ALL = (CHO, DANG, HOAN_THANH, DA_GIAO)  # thứ tự = chiều đi tiến (RB6)


class MonTT:
    DANG_BAN = "Đang bán"
    TAM_HET = "Tạm hết"
    NGUNG_BAN = "Ngừng bán"
    ALL = (DANG_BAN, TAM_HET, NGUNG_BAN)


class HoaDonTT:
    CHUA_TT = "Chưa thanh toán"
    DA_TT = "Đã thanh toán"
    ALL = (CHUA_TT, DA_TT)


class PhuongThuc:
    TIEN_MAT = "Tiền mặt"
    CHUYEN_KHOAN = "Chuyển khoản"
    ALL = (TIEN_MAT, CHUYEN_KHOAN)


class ThanhToanTT:
    CHO_XAC_NHAN = "Chờ xác nhận"
    THANH_CONG = "Thành công"
    ALL = (CHO_XAC_NHAN, THANH_CONG)


class VaiTro:
    QUAN_LY = "Quản lý"
    PHUC_VU = "Phục vụ"
    BEP = "Bếp"
    THU_NGAN = "Thu ngân"
    ALL = (QUAN_LY, PHUC_VU, BEP, THU_NGAN)
