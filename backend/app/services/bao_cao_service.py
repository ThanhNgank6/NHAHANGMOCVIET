from sqlalchemy.orm import Session
from app.errors import NghiepVuError
from app.repositories import bao_cao_repo

def doanh_thu(db: Session, tu, den, theo):
    """Thống kê doanh thu theo ngày, tháng hoặc ca."""

    if tu is None or den is None:
        raise NghiepVuError(
            "Vui lòng chọn ngày bắt đầu và ngày kết thúc"
        )

    if tu > den:
        raise NghiepVuError(
            "Ngày bắt đầu không được lớn hơn ngày kết thúc"
        )

    if theo not in ("ngay", "thang", "ca"):
        raise NghiepVuError(
            "Kiểu thống kê phải là ngay, thang hoặc ca"
        )

    ds_giao_dich = bao_cao_repo.doanh_thu_theo_ngay(
        db, tu, den
    )

    ket_qua = {}

    for tt, hd in ds_giao_dich:
        ngay_gio = tt.NgayTT

        if theo == "ngay":
            khoa = ngay_gio.date()
            nhan = ngay_gio.strftime("%d/%m/%Y")

        elif theo == "thang":
            khoa = (ngay_gio.year, ngay_gio.month)
            nhan = ngay_gio.strftime("%m/%Y")

        else:
            if ngay_gio.hour < 12:
                khoa = 0
                nhan = "Sáng"

            elif ngay_gio.hour < 17:
                khoa = 1
                nhan = "Chiều"

            else:
                khoa = 2
                nhan = "Tối"

        if khoa not in ket_qua:
            ket_qua[khoa] = {
                "Nhan": nhan,
                "MaHoaDon": set(),
                "TienMat": 0,
                "ChuyenKhoan": 0
            }

        dong = ket_qua[khoa]

        # Mỗi hóa đơn chỉ được đếm một lần trong một nhóm.
        dong["MaHoaDon"].add(hd.MaHD)

        if tt.PhuongThuc == "Tiền mặt":
            dong["TienMat"] += tt.SoTien

        elif tt.PhuongThuc == "Chuyển khoản":
            dong["ChuyenKhoan"] += tt.SoTien

    ket_qua_cuoi = []

    for khoa in sorted(ket_qua.keys()):
        dong = ket_qua[khoa]

        tien_mat = dong["TienMat"]
        chuyen_khoan = dong["ChuyenKhoan"]

        ket_qua_cuoi.append({
            "Nhan": dong["Nhan"],
            "SoHoaDon": len(dong["MaHoaDon"]),
            "TienMat": tien_mat,
            "ChuyenKhoan": chuyen_khoan,
            "TongDoanhThu": tien_mat + chuyen_khoan
        })

    return ket_qua_cuoi