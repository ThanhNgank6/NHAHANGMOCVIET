"""Kiểm thử ngày 2 – Lê Thị Thanh Ngân: gọi món (RB8–RB11) và bếp (RB6 chế biến)."""
from test_smoke import client, login


def _mon_moi(ten, gia=60000):
    r = client.post("/api/mon-an", json={"MaTD": 1, "TenMon": ten, "DonGia": gia, "NhomMon": "Món thử"},
                    headers=login("quanly"))
    return r.json()


def _ban_trong():
    ds = client.get("/api/ban", headers=login("phucvu")).json()
    return next(b for b in ds if b["TrangThai"] == "Trống")


def _tao_don(ma_mon, ma_ban=None, sl=1):
    body = {"HinhThuc": "Tại bàn", "MaBan": ma_ban or 1,  # mặc định Bàn 1; test cần bàn Trống thì truyền ma_ban riêng
            "ChiTiet": [{"MaMon": ma_mon, "SoLuong": sl}]}
    r = client.post("/api/don-hang", json=body, headers=login("phucvu"))
    assert r.status_code == 201, r.text
    return r.json()


def _trang_thai_ban(ma_ban):
    ds = client.get("/api/ban", headers=login("phucvu")).json()
    return next(b["TrangThai"] for b in ds if b["MaBan"] == ma_ban)


# ---------- RB9 ----------
def test_rb9_chi_goi_mon_dang_ban():
    m = _mon_moi("Món thử RB9")
    quanly = login("quanly")
    ban = 1
    for tt in ("Tạm hết", "Ngừng bán"):
        client.patch(f"/api/mon-an/{m['MaMon']}/trang-thai", json={"TrangThaiPhucVu": tt}, headers=quanly)
        body = {"HinhThuc": "Tại bàn", "MaBan": ban, "ChiTiet": [{"MaMon": m["MaMon"], "SoLuong": 1}]}
        assert client.post("/api/don-hang", json=body, headers=login("phucvu")).status_code == 400
    # món Đang bán thì gọi được, rồi chuyển Tạm hết thì không thêm được nữa
    ok = _mon_moi("Món thử RB9 – còn bán")
    don = _tao_don(ok["MaMon"])
    client.patch(f"/api/mon-an/{ok['MaMon']}/trang-thai", json={"TrangThaiPhucVu": "Tạm hết"}, headers=quanly)
    r = client.post(f"/api/don-hang/{don['MaDH']}/chi-tiet", json={"MaMon": ok["MaMon"], "SoLuong": 1},
                    headers=login("phucvu"))
    assert r.status_code == 400


# ---------- đơn tại bàn đặt bàn = Đang phục vụ ----------
def test_don_tai_ban_chuyen_ban_dang_phuc_vu():
    ban = _ban_trong()["MaBan"]
    m = _mon_moi("Món thử bàn")
    _tao_don(m["MaMon"], ma_ban=ban)
    assert _trang_thai_ban(ban) == "Đang phục vụ"


# ---------- thêm món + RB10 ----------
def test_them_mon_chot_don_gia_rb10():
    q, pv = login("quanly"), login("phucvu")
    a = _mon_moi("Món thử thêm A", 40000)
    b = _mon_moi("Món thử thêm B", 80000)
    don = _tao_don(a["MaMon"])
    r = client.post(f"/api/don-hang/{don['MaDH']}/chi-tiet", json={"MaMon": b["MaMon"], "SoLuong": 2}, headers=pv)
    assert r.status_code == 201 and r.json()["DonGia"] == 80000 and r.json()["TrangThaiCheBien"] == "Chờ chế biến"
    client.put(f"/api/mon-an/{b['MaMon']}", json={"MaTD": 1, "TenMon": "Món thử thêm B", "DonGia": 90000,
                                                  "NhomMon": "Món thử"}, headers=q)
    don2 = client.get(f"/api/don-hang/{don['MaDH']}", headers=pv).json()
    assert sorted(c["DonGia"] for c in don2["chi_tiet"]) == [40000, 80000]  # RB10: giá cũ giữ nguyên
    assert client.post("/api/don-hang/99999/chi-tiet", json={"MaMon": a["MaMon"], "SoLuong": 1},
                       headers=pv).status_code == 404


# ---------- RB11 + RB8 ----------
def test_rb11_sua_xoa_chi_tiet_khi_cho_che_bien():
    pv = login("phucvu")
    a, b = _mon_moi("Món thử RB11 A"), _mon_moi("Món thử RB11 B")
    don = _tao_don(a["MaMon"])
    ct2 = client.post(f"/api/don-hang/{don['MaDH']}/chi-tiet", json={"MaMon": b["MaMon"], "SoLuong": 1},
                      headers=pv).json()
    ct1 = don["chi_tiet"][0]
    # còn "Chờ chế biến" -> sửa được
    r = client.put(f"/api/don-hang/chi-tiet/{ct2['MaCTDH']}", json={"SoLuong": 5, "YeuCauRieng": "ít cay"}, headers=pv)
    assert r.status_code == 200 and r.json()["SoLuong"] == 5 and r.json()["DonGia"] == b["DonGia"]
    assert client.put(f"/api/don-hang/chi-tiet/{ct2['MaCTDH']}", json={"SoLuong": 0}, headers=pv).status_code == 422
    # bếp bắt đầu chế biến -> không sửa/xóa được
    assert client.patch(f"/api/bep/chi-tiet/{ct2['MaCTDH']}/tiep-nhan", headers=login("bep")).status_code == 200
    assert client.put(f"/api/don-hang/chi-tiet/{ct2['MaCTDH']}", json={"SoLuong": 1}, headers=pv).status_code == 400
    assert client.delete(f"/api/don-hang/chi-tiet/{ct2['MaCTDH']}", headers=pv).status_code == 400
    # món còn chờ thì xóa được
    assert client.delete(f"/api/don-hang/chi-tiet/{ct1['MaCTDH']}", headers=pv).status_code == 204
    con_lai = client.get(f"/api/don-hang/{don['MaDH']}", headers=pv).json()["chi_tiet"]
    assert [c["MaCTDH"] for c in con_lai] == [ct2["MaCTDH"]]


def test_rb8_khong_xoa_mon_cuoi_cua_don():
    pv = login("phucvu")
    don = _tao_don(_mon_moi("Món thử RB8 xóa")["MaMon"])
    r = client.delete(f"/api/don-hang/chi-tiet/{don['chi_tiet'][0]['MaCTDH']}", headers=pv)
    assert r.status_code == 400
    assert len(client.get(f"/api/don-hang/{don['MaDH']}", headers=pv).json()["chi_tiet"]) == 1


# ---------- hủy đơn ----------
def test_huy_don_tra_ban_ve_trong_va_khong_huy_lan_hai():
    pv = login("phucvu")
    ban = _ban_trong()["MaBan"]
    don = _tao_don(_mon_moi("Món thử hủy")["MaMon"], ma_ban=ban)
    assert _trang_thai_ban(ban) == "Đang phục vụ"
    r = client.patch(f"/api/don-hang/{don['MaDH']}/huy", headers=pv)
    assert r.status_code == 200 and r.json()["TrangThai"] == "Đã hủy"
    assert _trang_thai_ban(ban) == "Trống"
    assert client.patch(f"/api/don-hang/{don['MaDH']}/huy", headers=pv).status_code == 400  # đã hủy
    ct = don["chi_tiet"][0]
    assert client.put(f"/api/don-hang/chi-tiet/{ct['MaCTDH']}", json={"SoLuong": 3}, headers=pv).status_code == 400
    assert client.patch("/api/don-hang/99999/huy", headers=pv).status_code == 404


def test_khong_huy_don_da_co_mon_dang_che_bien():
    pv = login("phucvu")
    don = _tao_don(_mon_moi("Món thử hủy muộn")["MaMon"])
    client.patch(f"/api/bep/chi-tiet/{don['chi_tiet'][0]['MaCTDH']}/tiep-nhan", headers=login("bep"))
    assert client.patch(f"/api/don-hang/{don['MaDH']}/huy", headers=pv).status_code == 400


# ---------- Bếp: RB6 ----------
def test_rb6_che_bien_chi_di_tien_tung_buoc():
    bep = login("bep")
    don = _tao_don(_mon_moi("Món thử RB6")["MaMon"])
    ct = don["chi_tiet"][0]["MaCTDH"]
    tt = lambda v: client.patch(f"/api/bep/chi-tiet/{ct}/trang-thai", json={"TrangThaiCheBien": v}, headers=bep)
    assert tt("Hoàn thành").status_code == 400  # nhảy cóc từ Chờ chế biến
    r = client.patch(f"/api/bep/chi-tiet/{ct}/tiep-nhan", headers=bep)
    assert r.status_code == 200 and r.json()["TrangThaiCheBien"] == "Đang chế biến"
    assert client.patch(f"/api/bep/chi-tiet/{ct}/tiep-nhan", headers=bep).status_code == 400  # tiếp nhận lại
    assert tt("Chờ chế biến").status_code == 400  # đi lùi
    assert tt("Đã giao").status_code == 400  # nhảy cóc
    assert tt("Nấu xong").status_code == 400  # RB1
    assert tt("Hoàn thành").json()["TrangThaiCheBien"] == "Hoàn thành"
    assert tt("Đã giao").json()["TrangThaiCheBien"] == "Đã giao"
    assert tt("Hoàn thành").status_code == 400  # không lùi từ Đã giao
    assert client.patch("/api/bep/chi-tiet/99999/tiep-nhan", headers=bep).status_code == 404


def test_phieu_mon_cua_bep_va_phan_quyen():
    bep = login("bep")
    don = _tao_don(_mon_moi("Món thử phiếu bếp")["MaMon"])
    ct = don["chi_tiet"][0]["MaCTDH"]
    ds = client.get("/api/bep/phieu-mon", headers=bep).json()
    mine = next(c for c in ds if c["MaCTDH"] == ct)
    assert mine["TrangThaiCheBien"] == "Chờ chế biến" and mine["TenBan"].startswith("Bàn") and mine["MaDH"] == don["MaDH"]
    # đã giao thì khỏi phiếu bếp
    client.patch(f"/api/bep/chi-tiet/{ct}/tiep-nhan", headers=bep)
    for v in ("Hoàn thành", "Đã giao"):
        client.patch(f"/api/bep/chi-tiet/{ct}/trang-thai", json={"TrangThaiCheBien": v}, headers=bep)
    assert all(c["MaCTDH"] != ct for c in client.get("/api/bep/phieu-mon", headers=bep).json())
    # đơn bị hủy thì món cũng khỏi phiếu bếp
    don2 = _tao_don(_mon_moi("Món thử phiếu hủy")["MaMon"])
    client.patch(f"/api/don-hang/{don2['MaDH']}/huy", headers=login("phucvu"))
    assert all(c["MaDH"] != don2["MaDH"] for c in client.get("/api/bep/phieu-mon", headers=bep).json())
    # phân quyền
    assert client.get("/api/bep/phieu-mon", headers=login("phucvu")).status_code == 403
    assert client.patch(f"/api/bep/chi-tiet/{ct}/tiep-nhan", headers=login("thungan")).status_code == 403
    assert client.put(f"/api/don-hang/chi-tiet/{ct}", json={"SoLuong": 2}, headers=login("bep")).status_code == 403
    assert client.patch(f"/api/don-hang/{don2['MaDH']}/huy", headers=login("thungan")).status_code == 403
