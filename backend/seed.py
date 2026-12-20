"""Nạp dữ liệu mẫu:  python seed.py   (chạy lại được, không nhân đôi dữ liệu)"""
from app import models  # noqa: F401
from app.constants import VaiTro
from app.database import Base, SessionLocal, engine
from app.models import Ban, KhachHang, MonAn, NhanVien, ThucDon
from app.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if db.query(NhanVien).count() == 0:
    for ten, hoten, sdt, vt in [
        ("quanly", "Nguyễn Quản Lý", "0900000001", VaiTro.QUAN_LY),
        ("phucvu", "Trần Phục Vụ", "0900000002", VaiTro.PHUC_VU),
        ("bep", "Lê Bếp", "0900000003", VaiTro.BEP),
        ("thungan", "Phạm Thu Ngân", "0900000004", VaiTro.THU_NGAN),
    ]:
        db.add(NhanVien(TenDangNhap=ten, TenNV=hoten, SDT=sdt, VaiTro=vt,
                        MatKhau=hash_password("123456")))

if db.query(Ban).count() == 0:
    for i in range(1, 9):
        db.add(Ban(TenBan=f"Bàn {i}", ViTri="Tầng 1" if i <= 5 else "Tầng 2", SucChua=4 if i % 2 else 6))

if db.query(ThucDon).count() == 0:
    td = ThucDon(TenTD="Thực đơn chính")
    db.add(td)
    db.flush()
    for ten, gia, nhom in [("Gỏi cuốn tôm thịt", 45000, "Khai vị"), ("Chả giò", 40000, "Khai vị"),
                           ("Canh chua cá lóc", 95000, "Món canh"), ("Cá kho tộ", 120000, "Món chính"),
                           ("Gà nướng mật ong", 180000, "Món chính"), ("Bò lúc lắc", 160000, "Món chính"),
                           ("Rau muống xào tỏi", 50000, "Món thêm"), ("Cơm trắng", 10000, "Món thêm"),
                           ("Trà đá", 5000, "Đồ uống"), ("Nước ép cam", 35000, "Đồ uống")]:
        db.add(MonAn(MaTD=td.MaTD, TenMon=ten, DonGia=gia, NhomMon=nhom))

if db.query(KhachHang).count() == 0:
    db.add(KhachHang(HoTen="Khách mẫu", SDT="0911111111"))

db.commit()
print("Đã nạp dữ liệu mẫu. Tài khoản: quanly / phucvu / bep / thungan – mật khẩu 123456")
