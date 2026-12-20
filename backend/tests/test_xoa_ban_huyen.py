"""Kiểm thử chức năng xóa bàn.
Thành viên: Phan Lê Mỹ Huyền.
"""

from datetime import datetime
from types import SimpleNamespace

import pytest

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.constants import BanTT, DatBanTT, VaiTro
from app.database import Base, get_db
from app.errors import NghiepVuError
from app.models import Ban, DatBan, KhachHang
from app.routers import ban
from app.security import get_current_user


URL = "/api/ban/1"


# Khởi tạo cơ sở dữ liệu kiểm thử riêng
@pytest.fixture
def api(tmp_path):

    engine = create_engine(
        "sqlite:///" + (tmp_path / "ban.db").as_posix(),
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(engine)

    Session = sessionmaker(
        bind=engine,
        autoflush=False
    )

    # Tạo bàn thử nghiệm
    with Session.begin() as db:
        db.add(
            Ban(
                MaBan=1,
                TenBan="Bàn thử",
                ViTri="Tầng 1",
                SucChua=4
            )
        )

    def db_test():
        with Session() as db:
            yield db

    app = FastAPI()
    app.include_router(ban.router)

    # Giả lập tài khoản quản lý
    user = SimpleNamespace(
        VaiTro=VaiTro.QUAN_LY
    )

    app.dependency_overrides[get_db] = db_test

    app.dependency_overrides[
        get_current_user
    ] = lambda: user

    @app.exception_handler(NghiepVuError)
    async def loi(request, exc):
        return JSONResponse(
            {"detail": exc.message},
            status_code=exc.status_code
        )

    with TestClient(app) as client:
        yield client, Session, user

    engine.dispose()


# TEST 01: Xóa bàn trống thành công
def test_xoa_ban_trong(api):
    c, Session, _ = api

    assert c.delete(URL).status_code == 200

    # Kiểm tra bàn đã bị xóa khỏi CSDL
    with Session() as db:
        assert db.get(Ban, 1) is None

    # Xóa lại bàn không tồn tại
    assert c.delete(URL).status_code == 404


# TEST 02-03: Không cho xóa bàn đang sử dụng
@pytest.mark.parametrize("tt", [
    BanTT.DA_DAT,
    BanTT.DANG_PHUC_VU
])
def test_ban_dang_dung(api, tt):
    c, Session, _ = api

    with Session.begin() as db:
        db.get(Ban, 1).TrangThai = tt

    # Từ chối xóa bàn
    assert c.delete(URL).status_code == 409

    # Dữ liệu bàn phải được giữ nguyên
    with Session() as db:
        assert db.get(Ban, 1).TrangThai == tt


# TEST 04-06: Kiểm tra phân quyền xóa bàn
@pytest.mark.parametrize("role", [
    VaiTro.PHUC_VU,
    VaiTro.BEP,
    VaiTro.THU_NGAN
])
def test_khong_co_quyen(api, role):
    c, Session, user = api

    user.VaiTro = role

    # Người không có quyền nhận lỗi 403
    assert c.delete(URL).status_code == 403

    # Bàn vẫn tồn tại
    with Session() as db:
        assert db.get(Ban, 1) is not None


# TEST 07: Không xóa bàn có lịch sử đặt bàn
def test_giu_lich_su_dat_ban(api):
    c, Session, _ = api

    with Session.begin() as db:

        # Tạo khách hàng thử nghiệm
        kh = KhachHang(
            HoTen="Khách thử",
            SDT="0900000000"
        )

        db.add(kh)
        db.flush()

        # Tạo một lượt đặt bàn đã hủy
        db.add(
            DatBan(
                MaKH=kh.MaKH,
                MaBan=1,
                SoKhach=2,
                NgayGioDen=datetime(2025, 1, 1, 18),
                TrangThai=DatBanTT.DA_HUY
            )
        )

    # Không được xóa bàn có lịch sử
    assert c.delete(URL).status_code == 409

    with Session() as db:
        assert db.get(Ban, 1) is not None
        assert db.query(DatBan).count() == 1