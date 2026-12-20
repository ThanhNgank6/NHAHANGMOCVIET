"""Kiểm thử chức năng đặt bàn UC01.
Thành viên: Phan Lê Mỹ Huyền.
"""

from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import config
from app.database import Base, get_db
from app.errors import NghiepVuError
from app.models import Ban
from app.constants import BanTT, DatBanTT as TT, VaiTro
from app.routers.dat_ban import router
from app.security import get_current_user
from app.services import dat_ban_service as svc


URL = "/api/dat-ban"

# Thời gian giả lập để kiểm thử
NOW = datetime(2030, 1, 2, 10)


# Khởi tạo môi trường kiểm thử riêng
@pytest.fixture
def api(tmp_path, monkeypatch):

    engine = create_engine(
        "sqlite:///" + (tmp_path / "test.db").as_posix(),
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(engine)

    Session = sessionmaker(
        bind=engine,
        autoflush=False
    )

    # Tạo hai bàn mẫu, mỗi bàn có 4 chỗ
    with Session.begin() as db:
        db.add_all([
            Ban(
                TenBan=f"Bàn {i}",
                SucChua=4,
                ViTri="Tầng 1"
            )
            for i in (1, 2)
        ])

    def sessions():
        with Session() as db:
            yield db

    app = FastAPI()
    app.include_router(router)

    app.dependency_overrides[get_db] = sessions

    # Giả lập nhân viên phục vụ
    user = SimpleNamespace(
        VaiTro=VaiTro.PHUC_VU
    )

    app.dependency_overrides[get_current_user] = lambda: user

    @app.exception_handler(NghiepVuError)
    async def handle(request, exc):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message}
        )

    # Thiết lập cấu hình kiểm thử
    monkeypatch.setattr(
        svc, "_now", lambda: NOW
    )

    monkeypatch.setattr(
        config,
        "THOI_LUONG_SU_DUNG_BAN_GIO",
        2
    )

    monkeypatch.setattr(
        config,
        "THOI_GIAN_GIU_BAN_PHUT",
        15
    )

    with TestClient(app) as client:
        client.user = user
        client.sessions = Session

        yield client

    engine.dispose()


# Tạo dữ liệu đặt bàn mẫu
def body(minutes=60, **kw):
    return dict(
        HoTen="Khách thử",
        SDT="0901234567",
        MaBan=1,
        SoKhach=3,
        NgayGioDen=(
            NOW + timedelta(minutes=minutes)
        ).isoformat()
    ) | kw


# Lấy trạng thái bàn hiện tại
def status(api, ma=1):
    with api.sessions() as db:
        return db.get(Ban, ma).TrangThai


# Tạo một lượt đặt bàn hợp lệ
def create(api):
    r = api.post(URL, json=body())

    assert r.status_code == 201, r.text

    assert (
        r.json()["TrangThai"]
        == TT.CHO_XAC_NHAN
    )

    assert r.json()["HoTen"] == "Khách thử"

    return URL + "/" + str(r.json()["MaDB"])


# TEST 01-06: Kiểm tra dữ liệu đầu vào
@pytest.mark.parametrize("payload,code", [
    (body(-1), 400),
    (body(SoKhach=5), 400),
    (body(SoKhach=0), 422),
    (body(SDT="123"), 422),
    (body(MaBan=99), 404),
    (body(HoTen=" "), 400)
])
def test_du_lieu(api, payload, code):

    assert api.post(
        URL,
        json=payload
    ).status_code == code

    # Không được lưu dữ liệu sai vào CSDL
    assert api.get(URL).json() == []


# TEST 07: RB4 - Kiểm tra trùng lịch
def test_rb4(api):

    create(api)

    # Hai lượt cách nhau 119 phút -> từ chối
    assert api.post(
        URL,
        json=body(179)
    ).status_code == 409

    # Hai lượt cách nhau đúng 120 phút -> hợp lệ
    assert api.post(
        URL,
        json=body(180)
    ).status_code == 201

    # Cùng giờ nhưng khác bàn -> hợp lệ
    assert api.post(
        URL,
        json=body(MaBan=2)
    ).status_code == 201


# TEST 08: Kiểm tra sửa và lọc đặt bàn
def test_loc_sua(api):

    url = create(api)

    # Sửa số khách
    assert api.put(
        url,
        json=body(SoKhach=4)
    ).status_code == 200

    # Chuyển sang bàn 2
    assert api.put(
        url,
        json=body(MaBan=2)
    ).json()["MaBan"] == 2

    assert status(api) == BanTT.TRONG

    assert status(api, 2) == BanTT.DA_DAT

    # Lọc theo ngày và trạng thái
    assert len(api.get(
        URL,
        params={
            "ngay": "2030-01-02",
            "trang_thai": TT.CHO_XAC_NHAN
        }
    ).json()) == 1

    # Ngày không có lượt đặt
    assert api.get(
        URL,
        params={"ngay": "2030-01-03"}
    ).json() == []


# TEST 09: RB6 và RB7 - Chuyển trạng thái
def test_rb6_rb7(api):

    url = create(api)

    # Chưa xác nhận thì không được nhận bàn
    assert api.patch(
        url + "/nhan-ban"
    ).status_code == 400

    # Xác nhận đặt bàn
    assert api.patch(
        url + "/xac-nhan"
    ).json()["TrangThai"] == TT.DA_XAC_NHAN

    # Nhận bàn
    assert api.patch(
        url + "/nhan-ban"
    ).json()["TrangThai"] == TT.DA_NHAN_BAN

    # Bàn phải chuyển sang đang phục vụ
    assert status(api) == BanTT.DANG_PHUC_VU

    # Không được hủy khi đã nhận bàn
    assert api.patch(
        url + "/huy"
    ).status_code == 400

    # Không được sửa khi đã nhận bàn
    assert api.put(
        url,
        json=body()
    ).status_code == 400


# TEST 10: Hủy khi còn lượt đặt khác
def test_huy_con_lich(api):

    url = create(api)

    # Tạo thêm một lượt đặt khác
    api.post(URL, json=body(180))

    # Hủy lượt đầu tiên
    assert api.patch(
        url + "/huy",
        json={"LyDo": "Khách bận"}
    ).json()["LyDoHuy"] == "Khách bận"

    # Bàn vẫn còn lượt đặt khác
    assert status(api) == BanTT.DA_DAT

    # Có thể đặt lại khung giờ vừa hủy
    assert api.post(
        URL,
        json=body()
    ).status_code == 201


# TEST 11: Kiểm tra khách không đến
def test_khong_den(api, monkeypatch):

    url = create(api)

    api.patch(url + "/xac-nhan")

    # Đúng 15 phút giữ bàn
    monkeypatch.setattr(
        svc,
        "_now",
        lambda: NOW + timedelta(minutes=75)
    )

    assert api.patch(
        url + "/khong-den"
    ).status_code == 400

    # Quá thời gian giữ bàn
    monkeypatch.setattr(
        svc,
        "_now",
        lambda: NOW + timedelta(minutes=76)
    )

    assert api.patch(
        url + "/khong-den"
    ).json()["TrangThai"] == TT.KHONG_DEN

    # Không còn lượt đặt khác thì bàn về trống
    assert status(api) == BanTT.TRONG


# TEST 12: NF03 - Kiểm tra phân quyền
def test_phan_quyen(api):

    # Bếp và thu ngân không được quản lý đặt bàn
    for role in (VaiTro.BEP, VaiTro.THU_NGAN):

        api.user.VaiTro = role

        assert api.get(URL).status_code == 403

        assert api.post(
            URL,
            json=body()
        ).status_code == 403

    # Quản lý được phép truy cập
    api.user.VaiTro = VaiTro.QUAN_LY

    assert api.get(URL).status_code == 200