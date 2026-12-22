from datetime import date

from fastapi.testclient import TestClient

from app.main import app
from seed import db  # noqa: F401  (nạp dữ liệu mẫu)

c = TestClient(app)


def h(u):
    r = c.post("/api/auth/login", json={"TenDangNhap": u, "MatKhau": "123456"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def test_thanh_toan_bao_cao_va_rang_buoc():
    ql, bep, tn = h("quanly"), h("bep"), h("thungan")
    ban = c.post("/api/ban", headers=ql, json={"TenBan": "T1", "ViTri": "Test", "SucChua": 4}).json()["MaBan"]
    mon = c.get("/api/mon-an", headers=ql).json()[0]["MaMon"]
    bao_cao = f"/api/bao-cao/doanh-thu?tu={date.today()}&den={date.today()}"
    truoc = sum(r["TongDoanhThu"] for r in c.get(bao_cao, headers=ql).json())

    def tao(body):
        r = c.post("/api/don-hang", headers=ql, json={**body, "ChiTiet": [{"MaMon": mon, "SoLuong": 1}]})
        assert r.status_code == 201, r.text
        return r.json()

    don = tao({"HinhThuc": "Tại bàn", "MaBan": ban})
    r = c.patch(f"/api/ban/{ban}/trang-thai", headers=ql, json={"TrangThai": "Trống"})
    assert r.status_code == 409  # RB7
    hd = c.post(f"/api/hoa-don/don-hang/{don['MaDH']}", headers=tn).json()
    body = {"MaHD": hd["MaHD"], "PhuongThuc": "Chuyển khoản", "SoTien": hd["TongTien"]}
    tt = c.post("/api/thanh-toan", headers=tn, json=body).json()
    assert tt["TrangThai"] == "Chờ xác nhận"
    assert c.patch(f"/api/thanh-toan/{tt['MaTT']}/xac-nhan", headers=tn).status_code == 200
    assert c.post("/api/thanh-toan", headers=tn, json=body).status_code == 409  # RB15
    assert [b for b in c.get("/api/ban", headers=ql).json() if b["MaBan"] == ban][0]["TrangThai"] == "Trống"
    sau = sum(r["TongDoanhThu"] for r in c.get(bao_cao, headers=ql).json())
    assert sau - truoc == hd["TongTien"]

    md = tao({"HinhThuc": "Mang đi", "ThongTinNhanMon": "A - 0900000000"})
    ct = md["chi_tiet"][0]["MaCTDH"]
    assert c.patch(f"/api/bep/chi-tiet/{ct}/tiep-nhan", headers=bep).status_code == 400  # RB12
    r = c.patch(f"/api/mon-an/{mon}/trang-thai", headers=bep, json={"TrangThaiPhucVu": "Ngừng bán"})
    assert r.status_code == 403
    c.patch(f"/api/don-hang/{md['MaDH']}/huy", headers=ql)
    assert c.post(f"/api/hoa-don/don-hang/{md['MaDH']}", headers=tn).status_code == 400
    assert c.delete(f"/api/mon-an/{mon}", headers=ql).status_code == 204  # RB18
    m = [x for x in c.get("/api/mon-an", headers=ql).json() if x["MaMon"] == mon][0]
    assert m["TrangThaiPhucVu"] == "Ngừng bán"
    c.patch(f"/api/mon-an/{mon}/trang-thai", headers=ql, json={"TrangThaiPhucVu": "Đang bán"})