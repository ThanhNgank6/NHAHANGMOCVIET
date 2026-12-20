# Hệ thống quản lý đặt bàn, gọi món và thanh toán – Nhà hàng Mộc Việt

Sản phẩm cài đặt cho tiểu luận cuối kỳ môn **Phân tích thiết kế hướng đối tượng**
(GVHD: TS. Nguyễn Văn Thịnh – Khoa CNTT, Trường ĐH Sư phạm TP.HCM).
Nội dung bám theo Chương 1–3 của báo cáo: 10 use case (UC01–UC10), 18 ràng buộc toàn vẹn (RB1–RB18),
thiết kế CSDL, giao diện (Hình 13–22) và kiến trúc **3 lớp** (giao diện – nghiệp vụ – truy cập dữ liệu).

## 1. Chức năng (theo Bảng 7)

| Mã | Chức năng | Use case | Vai trò dùng |
|----|-----------|----------|--------------|
| F01, F02 | Đặt bàn; theo dõi và bố trí bàn | UC01 | Phục vụ |
| F03, F04 | Gọi món, đơn tại bàn / mang đi | UC02 | Phục vụ |
| F05 | Chuyển phiếu món đến bếp, cập nhật chế biến | UC03, UC04, UC05 | Phục vụ, Bếp |
| F06 | Lập hóa đơn | UC07 | Thu ngân |
| F07 | Thanh toán tiền mặt / chuyển khoản | UC06 | Thu ngân |
| F08 | Quản lý thực đơn, giá, còn/tạm hết | UC08 | Quản lý (Bếp: Tạm hết) |
| F10 | Thống kê doanh thu theo ngày/tháng/ca | UC10 | Quản lý |
| – | Quản lý nhân viên, phân quyền | UC09 | Quản lý |

F09 (phiếu bàn giao ca) chưa có trong thiết kế CSDL Chương 3 nên **để mục mở rộng** nếu còn thời gian.

## 2. Công nghệ

| Thành phần | Chọn | Lý do |
|------------|------|-------|
| Backend | **Python 3.11+ · FastAPI** | Viết nhanh, tự sinh tài liệu API tại `/docs` (chụp hình cho báo cáo) |
| ORM / CSDL | **SQLAlchemy 2 · SQLite** | Không cần cài máy chủ CSDL; đổi sang MySQL/PostgreSQL chỉ cần sửa `DATABASE_URL` |
| Xác thực | JWT (PyJWT) + phân quyền theo vai trò | Đáp ứng NF03, RB17 |
| Frontend | **React 18 · Vite · React Router · Axios** | Dev server có proxy `/api`, không lỗi CORS |
| Kiểm thử | pytest + TestClient | Kiểm thử các RBxx |

## 3. Kiến trúc 3 lớp và cấu trúc thư mục

```
mocviet/
├── backend/
│   ├── app/
│   │   ├── main.py            # khởi tạo FastAPI, gắn router, xử lý lỗi nghiệp vụ
│   │   ├── config.py          # cấu hình: T giờ dùng bàn (RB4), giữ bàn (RB6), VAT (RB14)
│   │   ├── constants.py       # miền giá trị trạng thái (Bảng 37 – RB1)
│   │   ├── security.py        # băm mật khẩu, JWT, require_roles()
│   │   ├── errors.py          # NghiepVuError / KhongTimThay / TrungLap
│   │   ├── models/            # CSDL: 1 file / nhóm bảng (Hình 12) + CHECK (RB1, RB2, RB3)
│   │   ├── schemas/           # dữ liệu vào/ra API (Pydantic)
│   │   ├── routers/           # TẦNG GIAO DIỆN/API  – nhận request, gọi service
│   │   ├── services/          # TẦNG NGHIỆP VỤ     – cài đặt RB4…RB18
│   │   └── repositories/      # TẦNG TRUY CẬP DỮ LIỆU – truy vấn DB
│   ├── tests/                 # pytest
│   ├── seed.py                # dữ liệu mẫu + 4 tài khoản demo
│   └── requirements.txt
└── frontend/
    └── src/
        ├── api/client.js      # axios, gắn token, xử lý 401
        ├── context/AuthContext.jsx
        ├── components/        # Layout (menu theo vai trò), RequireRole, ui.jsx (hàm/thành phần dùng chung)
        └── pages/             # 1 trang / giao diện ở mục 3.3 (Hình 13–22); api/mock.js = dữ liệu mẫu
```

**Đã làm sẵn (chạy được ngay):** toàn bộ model + ràng buộc CSDL, đăng nhập/JWT/phân quyền,
**Bàn** (đủ 3 lớp, dùng làm mẫu), khung 10 router, seed, test, và **toàn bộ giao diện React theo Hình 13–22**
(Đăng nhập, Sơ đồ bàn, Đơn hàng, Thực đơn + Bếp, Đặt bàn, Báo cáo, Nhân viên + Phân quyền, Thanh toán tiền mặt/chuyển khoản).
**Còn lại:** viết hàm trong `services/*_service.py` và `repositories/*_repo.py`
(đang `raise NotImplementedError` → API trả HTTP 501). Mỗi file stub đã ghi sẵn **UC, RB liên quan và gợi ý quy tắc** cần cài.

**Dữ liệu mẫu trên giao diện:** khi API trả 501 (hoặc backend chưa bật), các lời gọi GET được thay bằng dữ liệu mẫu trong
`frontend/src/api/mock.js` và hiện dải vàng "Đang hiển thị dữ liệu mẫu". Các nút ghi (POST/PUT/PATCH/DELETE) vẫn gọi API thật
nên sẽ báo "Chưa cài đặt" cho tới khi service được viết. Trước khi nộp, xóa phần mock trong `frontend/src/api/client.js`.

## 4. Cài đặt và chạy

Cần: Python 3.11+, Node.js 18+.

**Backend** (terminal 1)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python seed.py                  # tạo mocviet.db + dữ liệu mẫu
uvicorn app.main:app --reload   # http://localhost:8000  –  tài liệu API: /docs
```

**Frontend** (terminal 2)
```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

**Tài khoản demo** (mật khẩu `123456`): `quanly` · `phucvu` · `bep` · `thungan`
(khi chưa bật backend, 4 tài khoản này vẫn đăng nhập được ở chế độ dữ liệu mẫu để xem giao diện)

**Chạy test:** `cd backend && pytest`
**Làm lại CSDL từ đầu:** xóa `backend/mocviet.db` rồi `python seed.py`.

## 5. Danh sách API (hợp đồng giữa frontend và backend)

| Nhóm | Endpoint | Ai gọi | UC |
|------|----------|--------|----|
| Auth | `POST /api/auth/login` · `GET /api/auth/me` | Tất cả | – |
| Bàn ✅ | `GET/POST /api/ban` · `PUT /api/ban/{id}` · `PATCH /api/ban/{id}/trang-thai` | Phục vụ / Quản lý | F02 |
| Đặt bàn | `GET/POST /api/dat-ban` · `PUT /{id}` · `PATCH /{id}/xac-nhan\|nhan-ban\|huy\|khong-den` (huy nhận body tùy chọn `{"LyDo": ...}` → `LyDoHuy`) | Phục vụ | UC01 |
| Thực đơn | `GET/POST /api/mon-an` · `PUT /{id}` · `PATCH /{id}/trang-thai` · `DELETE /{id}` | Quản lý (Bếp: Tạm hết) | UC08 |
| Đơn hàng | `GET/POST /api/don-hang` · `GET /{id}` · `POST /{id}/chi-tiet` · `PUT/DELETE /chi-tiet/{id}` · `PATCH /{id}/huy` | Phục vụ | UC02 |
| Bếp | `GET /api/bep/phieu-mon` · `PATCH /api/bep/chi-tiet/{id}/tiep-nhan\|trang-thai` | Bếp | UC04, UC05 |
| Hóa đơn | `GET /api/hoa-don` · `GET /{id}` · `POST /api/hoa-don/don-hang/{ma_dh}` | Thu ngân | UC07 |
| Thanh toán | `GET /api/thanh-toan/hoa-don/{ma_hd}` · `POST /api/thanh-toan` · `PATCH /{id}/xac-nhan` | Thu ngân | UC06 |
| Báo cáo | `GET /api/bao-cao/doanh-thu?tu=&den=&theo=ngay\|thang\|ca` | Quản lý | UC10 |
| Nhân viên | `GET/POST /api/nhan-vien` · `PUT /{id}` · `PATCH /{id}/vai-tro\|nghi-viec` | Quản lý | UC09 |

Lỗi nghiệp vụ trả JSON `{"detail": "thông báo tiếng Việt"}` với mã 400/404/409 → frontend hiển thị bằng `errMsg(e)`.

## 6. Luồng nghiệp vụ chính (để demo)

1. **Phục vụ** đặt bàn (UC01) → xác nhận → khách đến: *nhận bàn* (Bàn = Đang phục vụ).
2. **Phục vụ** tạo đơn, gọi món (UC02) → món "Chờ chế biến" hiện bên **Bếp**.
3. **Bếp** tiếp nhận → Đang chế biến → Hoàn thành (UC04, UC05) → Phục vụ giao món (Đã giao).
4. **Thu ngân** lập hóa đơn (UC07) → thanh toán tiền mặt hoặc chuyển khoản (UC06) → Bàn về Trống.
5. **Quản lý** xem báo cáo doanh thu (UC10), quản lý thực đơn (UC08), nhân viên (UC09).
   Đơn **mang đi** phải thanh toán trước khi bếp chế biến (RB12).

## 7. Điểm cần cả nhóm thống nhất (lệch nhỏ so với báo cáo)

- **CSDL đã khớp Hình 12** (tên bảng, tên cột, khóa ngoại): `NhanVien.TenNV/MatKhau` (lưu mật khẩu đã băm), `DatBan.MaDB/LyDoHuy`, `DonHang.MaDB/ThongTinNhanMon/GhiChu`, `ChiTietDonHang.MaCTDH`, `MonAn.NhomMon`, `ThucDon.NgayApDung`, `HoaDon.GhiChuDieuChinh`. Đơn mang đi lưu người nhận dạng một chuỗi `"Tên – SĐT"` trong `ThongTinNhanMon`.
- **UC03 "chuyển phiếu đến bếp"**: không có bảng riêng; lưu đơn xong thì món "Chờ chế biến" tự hiện bên Bếp. **UC04 "tiếp nhận"** = chuyển sang "Đang chế biến". Ghi chú này vào Chương 4.
- **Vai trò** lưu 1 giá trị/nhân viên; **Quản lý** có quyền của mọi vai trò (RB17 cho phép kiêm nhiệm).
- **Tiền** lưu số nguyên (đồng). **VAT mặc định 0** (RB14 "nếu có áp dụng"); đổi qua `VAT_RATE`.
- **T = 2 giờ** (RB4) và **giữ bàn 15 phút** (RB6) là giá trị nhóm quy ước, nằm trong `config.py`.
- Bảng `Ban` chưa có trạng thái "Đã đặt" tự động theo giờ: xử lý khi tạo/xác nhận đặt bàn (RB7).

## 8. Quy ước làm việc nhóm

- Mỗi người làm trong **file của mình** (xem bảng phân công trong báo cáo) để tránh xung đột khi gộp code.
- Nhánh git: `main` (ổn định) · `tv-huyen` · `tv-ngan` · `tv-thu`; cuối mỗi ngày gộp vào `main`.
- Sửa `models/` hoặc `constants.py` → báo cả nhóm trước (ảnh hưởng mọi người); models phải luôn khớp Hình 12.
- Mọi quy tắc RBxx viết ở **service**, không viết trong router/trang React.
