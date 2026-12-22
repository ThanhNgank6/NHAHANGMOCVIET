from datetime import date
from test_smoke import client, login

def _tao_don_mang_di():
    """Tạo một đơn mang đi bằng món có sẵn trong dữ liệu mẫu."""
    h = login("phucvu")

    ds_mon = client.get("/api/mon-an", headers=h).json()
    assert len(ds_mon) > 0

    ma_mon = ds_mon[0]["MaMon"]

    body = {
        "HinhThuc": "Mang đi",
        "ThongTinNhanMon": "Khách kiểm thử - 0900000000",
        "ChiTiet": [
            {
                "MaMon": ma_mon,
                "SoLuong": 1
            }
        ]
    }

    r = client.post("/api/don-hang", json=body, headers=h)
    assert r.status_code == 201, r.text

    return r.json()


def _lap_hoa_don():
    """Tạo đơn hàng rồi lập hóa đơn cho đơn đó."""
    don = _tao_don_mang_di()

    r = client.post(
        f"/api/hoa-don/don-hang/{don['MaDH']}",
        headers=login("thungan")
    )

    assert r.status_code == 201, r.text

    return don, r.json()


def test_thanh_toan_tien_mat_thanh_cong():
    don, hd = _lap_hoa_don()

    r = client.post(
        "/api/thanh-toan",
        json={
            "MaHD": hd["MaHD"],
            "PhuongThuc": "Tiền mặt",
            "SoTien": hd["TongTien"],
            "TienKhachDua": hd["TongTien"] + 10000
        },
        headers=login("thungan")
    )

    assert r.status_code == 201, r.text

    tt = r.json()

    assert tt["TrangThai"] == "Thành công"
    assert tt["TienThua"] == 10000

    # Hóa đơn phải chuyển sang Đã thanh toán.
    hd_sau = client.get(
        f"/api/hoa-don/{hd['MaHD']}",
        headers=login("thungan")
    ).json()

    assert hd_sau["TrangThai"] == "Đã thanh toán"

    # Đơn hàng phải chuyển sang Đã thanh toán.
    don_sau = client.get(
        f"/api/don-hang/{don['MaDH']}",
        headers=login("thungan")
    ).json()

    assert don_sau["TrangThai"] == "Đã thanh toán"


def test_thanh_toan_tien_mat_khong_du():
    _, hd = _lap_hoa_don()

    r = client.post(
        "/api/thanh-toan",
        json={
            "MaHD": hd["MaHD"],
            "PhuongThuc": "Tiền mặt",
            "SoTien": hd["TongTien"],
            "TienKhachDua": hd["TongTien"] - 1
        },
        headers=login("thungan")
    )

    assert r.status_code == 400


def test_chuyen_khoan_cho_xac_nhan_va_xac_nhan_thanh_cong():
    don, hd = _lap_hoa_don()

    r = client.post(
        "/api/thanh-toan",
        json={
            "MaHD": hd["MaHD"],
            "PhuongThuc": "Chuyển khoản",
            "SoTien": hd["TongTien"]
        },
        headers=login("thungan")
    )

    assert r.status_code == 201, r.text

    tt = r.json()

    assert tt["TrangThai"] == "Chờ xác nhận"

    # Khi chưa xác nhận, hóa đơn vẫn chưa thanh toán.
    hd_truoc = client.get(
        f"/api/hoa-don/{hd['MaHD']}",
        headers=login("thungan")
    ).json()

    assert hd_truoc["TrangThai"] == "Chưa thanh toán"

    # Thu ngân xác nhận chuyển khoản.
    r2 = client.patch(
        f"/api/thanh-toan/{tt['MaTT']}/xac-nhan",
        headers=login("thungan")
    )

    assert r2.status_code == 200, r2.text
    assert r2.json()["TrangThai"] == "Thành công"

    # Hóa đơn và đơn hàng chuyển sang Đã thanh toán.
    hd_sau = client.get(
        f"/api/hoa-don/{hd['MaHD']}",
        headers=login("thungan")
    ).json()

    don_sau = client.get(
        f"/api/don-hang/{don['MaDH']}",
        headers=login("thungan")
    ).json()

    assert hd_sau["TrangThai"] == "Đã thanh toán"
    assert don_sau["TrangThai"] == "Đã thanh toán"


def test_khong_thanh_toan_lai_hoa_don_da_thanh_toan():
    _, hd = _lap_hoa_don()

    r = client.post(
        "/api/thanh-toan",
        json={
            "MaHD": hd["MaHD"],
            "PhuongThuc": "Tiền mặt",
            "SoTien": hd["TongTien"],
            "TienKhachDua": hd["TongTien"]
        },
        headers=login("thungan")
    )

    assert r.status_code == 201

    # Thanh toán lần thứ hai phải bị từ chối.
    r2 = client.post(
        "/api/thanh-toan",
        json={
            "MaHD": hd["MaHD"],
            "PhuongThuc": "Tiền mặt",
            "SoTien": 1000,
            "TienKhachDua": 1000
        },
        headers=login("thungan")
    )

    assert r2.status_code == 409


def test_xem_lich_su_thanh_toan():
    _, hd = _lap_hoa_don()

    r = client.post(
        "/api/thanh-toan",
        json={
            "MaHD": hd["MaHD"],
            "PhuongThuc": "Tiền mặt",
            "SoTien": hd["TongTien"],
            "TienKhachDua": hd["TongTien"]
        },
        headers=login("thungan")
    )

    assert r.status_code == 201

    ds = client.get(
        f"/api/thanh-toan/hoa-don/{hd['MaHD']}",
        headers=login("thungan")
    )

    assert ds.status_code == 200
    assert len(ds.json()) == 1


def test_bao_cao_doanh_thu_theo_ngay():
    ngay_hom_nay = date.today().isoformat()

    r = client.get(
        f"/api/bao-cao/doanh-thu?tu={ngay_hom_nay}&den={ngay_hom_nay}&theo=ngay",
        headers=login("quanly")
    )

    assert r.status_code == 200, r.text

    ds = r.json()
    assert isinstance(ds, list)

    if ds:
        dong = ds[0]
        assert "Nhan" in dong
        assert "SoHoaDon" in dong
        assert "TienMat" in dong
        assert "ChuyenKhoan" in dong
        assert "TongDoanhThu" in dong
        assert dong["TongDoanhThu"] == dong["TienMat"] + dong["ChuyenKhoan"]


def test_bao_cao_tu_ngay_lon_hon_den_ngay():
    r = client.get(
        "/api/bao-cao/doanh-thu?tu=2026-12-22&den=2026-12-01&theo=ngay",
        headers=login("quanly")
    )

    assert r.status_code == 400