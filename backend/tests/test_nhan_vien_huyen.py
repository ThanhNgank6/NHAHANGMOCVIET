"""Kiểm thử UC09 - Quản lý nhân viên.
Thành viên: Phan Lê Mỹ Huyền.
"""

import pytest
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.errors import NghiepVuError
from app.routers import auth, nhan_vien, dat_ban
from app.schemas.nhan_vien import NhanVienIn
from app.services import nhan_vien_service as svc


URL = "/api/nhan-vien"

# Dữ liệu nhân viên thử nghiệm
NV = dict(
    TenNV="Nhân viên thử",
    SDT="0900000099",
    TenDangNhap="Tèo",
    MatKhau="Demo@2026",
    VaiTro="Phục vụ"
)


# Hàm đăng nhập
def dang_nhap(c, ten):
    body = {
        "TenDangNhap": ten,
        "MatKhau": NV["MatKhau"]
    }

    return c.post("/api/auth/login", json=body)


# Lấy token xác thực
def quyen(c, ten):
    r = dang_nhap(c, ten)

    assert r.status_code == 200, r.text

    return {
        "Authorization": "Bearer " + r.json()["access_token"]
    }


# Tạo môi trường kiểm thử riêng
@pytest.fixture
def api(tmp_path):

    engine = create_engine(
        "sqlite:///" + (tmp_path / "nv.db").as_posix(),
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(engine)

    Session = sessionmaker(
        bind=engine,
        autoflush=False
    )

    def db_test():
        with Session() as db:
            yield db

    app = FastAPI()

    for module in (auth, nhan_vien, dat_ban):
        app.include_router(module.router)

    app.dependency_overrides[get_db] = db_test

    @app.exception_handler(NghiepVuError)
    async def loi(request, exc):
        return JSONResponse(
            {"detail": exc.message},
            status_code=exc.status_code
        )

    # Tạo tài khoản quản lý thử nghiệm
    with Session() as db:
        svc.them(
            db,
            NhanVienIn(**(NV | dict(
                TenNV="Quản lý thử",
                SDT="0900000001",
                TenDangNhap="ql",
                VaiTro="Quản lý"
            )))
        )

    with TestClient(app) as c:
        yield c, quyen(c, "ql")

    engine.dispose()


# Hàm hỗ trợ thêm nhân viên
def them(c, h):
    r = c.post(URL, headers=h, json=NV)

    assert r.status_code == 201, r.text

    # Không trả mật khẩu cho giao diện
    assert "MatKhau" not in r.json()

    return URL + "/" + str(r.json()["MaNV"])


# TEST 01: Thêm và sửa nhân viên
def test_them_sua(api):
    c, h = api

    path = them(c, h)

    assert len(c.get(URL, headers=h).json()) == 2

    r = c.put(
        path,
        headers=h,
        json=NV | {"TenNV": "Tên mới"}
    )

    assert r.status_code == 200
    assert r.json()["TenNV"] == "Tên mới"


# TEST 02-03: Kiểm tra RB3
# Trùng tên đăng nhập và số điện thoại
@pytest.mark.parametrize("doi,loi", [
    (
        {"SDT": "0900000088"},
        "Tên đăng nhập đã tồn tại"
    ),
    (
        {"TenDangNhap": "nam123"},
        "Số điện thoại đã tồn tại"
    ),
])
def test_trung_sau_nghi(api, doi, loi):
    c, h = api

    path = them(c, h)

    # Cho nhân viên nghỉ việc
    assert c.patch(
        path + "/nghi-viec",
        headers=h
    ).status_code == 200

    # Thêm nhân viên có thông tin trùng
    r = c.post(
        URL,
        headers=h,
        json=NV | doi
    )

    assert r.status_code == 409
    assert r.json()["detail"] == loi

    # Không phát sinh thêm nhân viên
    assert len(
        c.get(URL, headers=h).json()
    ) == 2


# TEST 04-07: Kiểm tra dữ liệu không hợp lệ
@pytest.mark.parametrize("doi,ma", [
    ({"SDT": "123"}, 422),
    ({"MatKhau": "123"}, 422),
    ({"VaiTro": "Khách"}, 400),
    ({"TenNV": "   "}, 400),
])
def test_du_lieu_sai(api, doi, ma):
    c, h = api

    assert c.post(
        URL,
        headers=h,
        json=NV | doi
    ).status_code == ma


# TEST 08: Kiểm tra phân quyền NF03
def test_doi_quyen(api):
    c, h = api

    path = them(c, h)

    # Đăng nhập bằng tài khoản nhân viên
    nv = quyen(c, "Tèo")

    # Phục vụ không được quản lý nhân viên
    assert c.get(
        URL,
        headers=nv
    ).status_code == 403

    # Phục vụ được quản lý đặt bàn
    assert c.get(
        "/api/dat-ban",
        headers=nv
    ).status_code == 200

    # Chuyển vai trò sang Bếp
    r = c.patch(
        path + "/vai-tro",
        headers=h,
        json={"VaiTro": "Bếp"}
    )

    assert r.status_code == 200
    assert r.json()["VaiTro"] == "Bếp"

    # Sau khi đổi quyền, Bếp không được đặt bàn
    assert c.get(
        "/api/dat-ban",
        headers=nv
    ).status_code == 403


# TEST 09: Kiểm tra nhân viên nghỉ việc
def test_nghi_viec(api):
    c, h = api

    path = them(c, h)

    # Kiểm tra đăng nhập trước khi nghỉ việc
    nv = quyen(c, "Tèo")

    # Cho nhân viên nghỉ việc
    r = c.patch(
        path + "/nghi-viec",
        headers=h
    )

    assert r.json()["TrangThaiLamViec"] == 0

    # Không cho phép đăng nhập lại
    assert dang_nhap(
        c, "Tèo"
    ).status_code == 401

    # Token cũ cũng không được phép truy cập
    assert c.get(
        "/api/auth/me",
        headers=nv
    ).status_code == 401