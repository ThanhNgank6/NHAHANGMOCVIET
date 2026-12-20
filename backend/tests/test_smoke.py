import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["DATABASE_URL"] = "sqlite:///./test_mocviet.db"
if os.path.exists("test_mocviet.db"):  # mỗi lần chạy test dùng CSDL sạch
    os.remove("test_mocviet.db")

from fastapi.testclient import TestClient  # noqa: E402

import seed  # noqa: E402,F401  (nạp dữ liệu mẫu)
from app.main import app  # noqa: E402

client = TestClient(app)


def login(user: str) -> dict:
    r = client.post("/api/auth/login", json={"TenDangNhap": user, "MatKhau": "123456"})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def test_login_sai_mat_khau():
    r = client.post("/api/auth/login", json={"TenDangNhap": "quanly", "MatKhau": "sai"})
    assert r.status_code == 401


def test_danh_sach_ban_can_dang_nhap():
    assert client.get("/api/ban").status_code == 401
    r = client.get("/api/ban", headers=login("phucvu"))
    assert r.status_code == 200 and len(r.json()) == 8


def test_chi_quan_ly_them_ban():
    body = {"TenBan": "Bàn 99", "ViTri": "Sân thượng", "SucChua": 4}
    assert client.post("/api/ban", json=body, headers=login("phucvu")).status_code == 403
    assert client.post("/api/ban", json=body, headers=login("quanly")).status_code == 201
    # RB3: trùng tên + vị trí
    assert client.post("/api/ban", json=body, headers=login("quanly")).status_code == 409


def test_chua_cai_dat_tra_501():
    r = client.get("/api/hoa-don", headers=login("thungan"))
    assert r.status_code == 501


def test_dang_nhap_tra_ve_ten_nv():
    r = client.post("/api/auth/login", json={"TenDangNhap": "quanly", "MatKhau": "123456"})
    assert r.json()["user"]["TenNV"] == "Nguyễn Quản Lý"


def test_mon_an_co_nhom_mon():
    r = client.get("/api/mon-an", headers=login("phucvu"))
    # mon-an chưa cài đặt có thể trả 501; khi đã cài thì phải có trường NhomMon
    assert r.status_code in (200, 501)
    if r.status_code == 200:
        assert "NhomMon" in r.json()[0]
