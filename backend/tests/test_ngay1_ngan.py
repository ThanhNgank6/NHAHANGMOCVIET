"""Kiểm thử ngày 1 – Lê Thị Thanh Ngân: thực đơn (UC08: RB1, RB2, RB3) và tạo/xem đơn hàng (UC02: RB8, RB10)."""
from test_smoke import client, login  # dùng chung CSDL test đã nạp seed


def _mon(ten, gia=50000, ma_td=1, nhom="Món thử"):
    return {"MaTD": ma_td, "TenMon": ten, "DonGia": gia, "NhomMon": nhom}


# ---------- UC08 Thực đơn ----------
def test_danh_sach_mon_co_du_lieu_seed():
    r = client.get("/api/mon-an", headers=login("phucvu"))
    assert r.status_code == 200
    ds = r.json()
    assert len(ds) >= 10 and "NhomMon" in ds[0] and ds[0]["TrangThaiPhucVu"] == "Đang bán"


def test_chi_quan_ly_them_mon_va_mac_dinh_dang_ban():
    body = _mon("Món thử quyền")
    assert client.post("/api/mon-an", json=body, headers=login("phucvu")).status_code == 403
    r = client.post("/api/mon-an", json=body, headers=login("quanly"))
    assert r.status_code == 201 and r.json()["TrangThaiPhucVu"] == "Đang bán"


def test_rb3_trung_ten_mon_trong_cung_thuc_don():
    body = _mon("Món thử RB3")
    assert client.post("/api/mon-an", json=body, headers=login("quanly")).status_code == 201
    assert client.post("/api/mon-an", json=body, headers=login("quanly")).status_code == 409


def test_rb2_don_gia_phai_lon_hon_0():
    for gia in (0, -1000):
        r = client.post("/api/mon-an", json=_mon("Món giá xấu", gia), headers=login("quanly"))
        assert r.status_code == 422


def test_them_mon_thuc_don_khong_ton_tai_tra_404():
    r = client.post("/api/mon-an", json=_mon("Món lạc thực đơn", ma_td=999), headers=login("quanly"))
    assert r.status_code == 404


def test_sua_mon_va_rb3_khi_doi_ten_trung():
    h = login("quanly")
    a = client.post("/api/mon-an", json=_mon("Món sửa A"), headers=h).json()
    client.post("/api/mon-an", json=_mon("Món sửa B"), headers=h)
    # sửa giữ nguyên tên của chính nó -> hợp lệ
    r = client.put(f"/api/mon-an/{a['MaMon']}", json=_mon("Món sửa A", 55000), headers=h)
    assert r.status_code == 200 and r.json()["DonGia"] == 55000
    # đổi tên trùng món khác -> RB3
    assert client.put(f"/api/mon-an/{a['MaMon']}", json=_mon("Món sửa B"), headers=h).status_code == 409
    assert client.put("/api/mon-an/99999", json=_mon("Không có"), headers=h).status_code == 404


def test_doi_trang_thai_mon_rb1():
    h = login("quanly")
    m = client.post("/api/mon-an", json=_mon("Món đổi trạng thái"), headers=h).json()
    url = f"/api/mon-an/{m['MaMon']}/trang-thai"
    r = client.patch(url, json={"TrangThaiPhucVu": "Tạm hết"}, headers=login("bep"))
    assert r.status_code == 200 and r.json()["TrangThaiPhucVu"] == "Tạm hết"
    assert client.patch(url, json={"TrangThaiPhucVu": "Hết sạch"}, headers=h).status_code == 400  # RB1
    assert client.patch(url, json={"TrangThaiPhucVu": "Ngừng bán"}, headers=login("phucvu")).status_code == 403


# ---------- UC02 Đơn hàng ----------
def _don_tai_ban(ma_mon, sl=2):
    return {"HinhThuc": "Tại bàn", "MaBan": 1, "ChiTiet": [{"MaMon": ma_mon, "SoLuong": sl}]}


def test_tao_don_tai_ban_va_xem_chi_tiet():
    h = login("phucvu")
    mon = client.get("/api/mon-an", headers=h).json()[0]
    r = client.post("/api/don-hang", json=_don_tai_ban(mon["MaMon"], 3), headers=h)
    assert r.status_code == 201
    don = r.json()
    assert don["TrangThai"] == "Đang phục vụ" and don["HinhThuc"] == "Tại bàn" and don["MaBan"] == 1
    ct = don["chi_tiet"][0]
    assert ct["SoLuong"] == 3 and ct["TrangThaiCheBien"] == "Chờ chế biến" and ct["TenBan"] == "Bàn 1"
    r2 = client.get(f"/api/don-hang/{don['MaDH']}", headers=h)
    assert r2.status_code == 200 and r2.json()["MaDH"] == don["MaDH"]
    ds = client.get("/api/don-hang", headers=login("thungan")).json()
    assert any(d["MaDH"] == don["MaDH"] for d in ds)


def test_rb10_chot_don_gia_luc_goi():
    h = login("phucvu")
    q = login("quanly")
    m = client.post("/api/mon-an", json=_mon("Món chốt giá", 70000), headers=q).json()
    don = client.post("/api/don-hang", json=_don_tai_ban(m["MaMon"], 1), headers=h).json()
    assert don["chi_tiet"][0]["DonGia"] == 70000
    client.put(f"/api/mon-an/{m['MaMon']}", json=_mon("Món chốt giá", 99000), headers=q)
    sau = client.get(f"/api/don-hang/{don['MaDH']}", headers=h).json()
    assert sau["chi_tiet"][0]["DonGia"] == 70000  # đổi giá món không ảnh hưởng đơn đã gọi


def test_rb8_don_phai_co_it_nhat_mot_mon_va_khong_luu_don_rong():
    h = login("phucvu")
    truoc = len(client.get("/api/don-hang", headers=h).json())
    r = client.post("/api/don-hang", json={"HinhThuc": "Tại bàn", "MaBan": 1, "ChiTiet": []}, headers=h)
    assert r.status_code == 422
    # một món không tồn tại -> cả đơn bị từ chối, không để lại đơn dở dang (một giao dịch)
    mon = client.get("/api/mon-an", headers=h).json()[0]
    bad = {"HinhThuc": "Tại bàn", "MaBan": 1,
           "ChiTiet": [{"MaMon": mon["MaMon"], "SoLuong": 1}, {"MaMon": 99999, "SoLuong": 1}]}
    assert client.post("/api/don-hang", json=bad, headers=h).status_code == 404
    assert len(client.get("/api/don-hang", headers=h).json()) == truoc


def test_tao_don_thieu_thong_tin_theo_hinh_thuc():
    h = login("phucvu")
    mon = client.get("/api/mon-an", headers=h).json()[0]["MaMon"]
    ct = [{"MaMon": mon, "SoLuong": 1}]
    assert client.post("/api/don-hang", json={"HinhThuc": "Tại bàn", "ChiTiet": ct}, headers=h).status_code == 400
    assert client.post("/api/don-hang", json={"HinhThuc": "Tại bàn", "MaBan": 999, "ChiTiet": ct}, headers=h).status_code == 404
    assert client.post("/api/don-hang", json={"HinhThuc": "Mang đi", "ChiTiet": ct}, headers=h).status_code == 400
    assert client.post("/api/don-hang", json={"HinhThuc": "Ăn tại chỗ", "ChiTiet": ct}, headers=h).status_code == 400  # RB1
    r = client.post("/api/don-hang", json={"HinhThuc": "Mang đi", "ThongTinNhanMon": "Anh Minh – 0902222222",
                                           "ChiTiet": ct}, headers=h)
    assert r.status_code == 201 and r.json()["MaBan"] is None
    assert r.json()["chi_tiet"][0]["TenBan"] == "Mang đi"


def test_phan_quyen_don_hang():
    mon = client.get("/api/mon-an", headers=login("phucvu")).json()[0]["MaMon"]
    body = _don_tai_ban(mon)
    assert client.post("/api/don-hang", json=body, headers=login("thungan")).status_code == 403  # chỉ Phục vụ/Quản lý tạo
    assert client.get("/api/don-hang", headers=login("bep")).status_code == 403
    assert client.get("/api/don-hang").status_code == 401


def test_chi_tiet_don_khong_ton_tai_va_loc_trang_thai():
    h = login("phucvu")
    assert client.get("/api/don-hang/99999", headers=h).status_code == 404
    assert client.get("/api/don-hang?trang_thai=Sai", headers=h).status_code == 400
    r = client.get("/api/don-hang?trang_thai=Đang phục vụ", headers=h)
    assert r.status_code == 200 and all(d["TrangThai"] == "Đang phục vụ" for d in r.json())