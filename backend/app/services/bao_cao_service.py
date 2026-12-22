"""UC10 – doanh thu chỉ tính hóa đơn Đã thanh toán, theo thời điểm thu đủ tiền."""
from app.constants import PhuongThuc, ThanhToanTT
from app.errors import NghiepVuError
from app.repositories import bao_cao_repo


def _nhan(luc, theo):
    if theo == "ngay":
        return luc.strftime("%d/%m")
    if theo == "thang":
        return luc.strftime("%m/%Y")
    return "Ca sáng" if luc.hour < 12 else "Ca chiều" if luc.hour < 17 else "Ca tối"


def doanh_thu(db, tu, den, theo):
    if tu > den:
        raise NghiepVuError("Ngày bắt đầu không được sau ngày kết thúc")
    da_thu = []
    for hd in bao_cao_repo.hoa_don_da_thanh_toan(db):
        tts = [t for t in hd.thanh_toan if t.TrangThai == ThanhToanTT.THANH_CONG]
        if tts:
            luc = max(t.NgayTT for t in tts)
            if tu <= luc.date() <= den:
                da_thu.append((luc, tts))
    kq = {}
    for luc, tts in sorted(da_thu, key=lambda x: x[0]):
        nhan = _nhan(luc, theo)
        r = kq.setdefault(nhan, dict(Nhan=nhan, SoHoaDon=0, TienMat=0, ChuyenKhoan=0, TongDoanhThu=0))
        r["SoHoaDon"] += 1
        for t in tts:
            r["TienMat" if t.PhuongThuc == PhuongThuc.TIEN_MAT else "ChuyenKhoan"] += t.SoTien
            r["TongDoanhThu"] += t.SoTien
    rows = list(kq.values())
    if theo == "ca":
        rows.sort(key=lambda r: ["Ca sáng", "Ca chiều", "Ca tối"].index(r["Nhan"]))
    return rows
