// Dữ liệu mẫu để xem giao diện khi backend chưa cài xong (HTTP 501) hoặc chưa bật.
// Chỉ dùng cho GET. Khi backend trả dữ liệu thật thì file này không được dùng.
const at = (h, m = 0) => { const d = new Date(); d.setHours(h, m, 0, 0); return d.toISOString().slice(0, 19); };
const ct = (MaCT, MaMon, SoLuong, DonGia, TrangThaiCheBien, extra = {}) => ({ MaCT, MaMon, SoLuong, DonGia, YeuCauRieng: null, TrangThaiCheBien, ...extra });

const MON = [
  [1, "Phở bò", 65000, "Món chính"], [2, "Gỏi cuốn", 55000, "Khai vị"], [3, "Cá kho tộ", 120000, "Món chính"],
  [4, "Canh chua cá", 95000, "Món canh", "Tạm hết"], [5, "Cơm trắng", 10000, "Món thêm"], [6, "Trà đá", 5000, "Đồ uống"],
  [7, "Chè hạt sen", 35000, "Tráng miệng"], [8, "Lẩu nấm", 250000, "Món chính", "Ngừng bán"],
].map(([MaMon, TenMon, DonGia, NhomMon, tt]) => ({ MaMon, MaTD: 1, TenMon, DonGia, NhomMon, TrangThaiPhucVu: tt || "Đang bán" }));

const DH = [
  { MaDH: 38, MaBan: 1, HinhThuc: "Tại bàn", TrangThai: "Đang phục vụ", NgayGio: at(18, 15), chi_tiet: [ct(1, 1, 2, 65000, "Đang chế biến"), ct(2, 2, 1, 55000, "Chờ chế biến"), ct(3, 3, 1, 120000, "Chờ chế biến"), ct(4, 5, 4, 10000, "Hoàn thành"), ct(5, 6, 4, 5000, "Đã giao")] },
  { MaDH: 37, MaBan: 4, HinhThuc: "Tại bàn", TrangThai: "Chờ thanh toán", NgayGio: at(18, 5), chi_tiet: [ct(6, 3, 2, 120000, "Đã giao"), ct(7, 1, 4, 65000, "Đã giao")] },
  { MaDH: 36, MaBan: null, HinhThuc: "Mang đi", TrangThai: "Đang phục vụ", NgayGio: at(17, 50), TenNguoiNhan: "Anh Minh", SDTNguoiNhan: "0902222222", chi_tiet: [ct(8, 7, 3, 35000, "Đang chế biến"), ct(9, 1, 1, 65000, "Chờ chế biến")] },
  { MaDH: 34, MaBan: 2, HinhThuc: "Tại bàn", TrangThai: "Đã thanh toán", NgayGio: at(17, 20), chi_tiet: [ct(10, 1, 2, 65000, "Đã giao"), ct(11, 2, 5, 55000, "Đã giao")] },
  { MaDH: 33, MaBan: null, HinhThuc: "Mang đi", TrangThai: "Đã thanh toán", NgayGio: at(17, 5), TenNguoiNhan: "Chị Lan", SDTNguoiNhan: "0903333333", chi_tiet: [ct(12, 1, 2, 65000, "Đã giao")] },
  { MaDH: 32, MaBan: 3, HinhThuc: "Tại bàn", TrangThai: "Đã hủy", NgayGio: at(16, 45), chi_tiet: [ct(13, 6, 1, 5000, "Chờ chế biến")] },
];
const row = (Nhan, SoHoaDon, TienMat, ChuyenKhoan) => ({ Nhan, SoHoaDon, TienMat, ChuyenKhoan, TongDoanhThu: TienMat + ChuyenKhoan });
const NV = [["Trần Minh Quân", "Quản lý"], ["Nguyễn Ngọc Anh", "Phục vụ"], ["Lê Văn Hùng", "Bếp"], ["Phạm Thu Hà", "Thu ngân"], ["Võ Đức Long", "Phục vụ"], ["Đặng Mai Chi", "Bếp"], ["Bùi Gia Huy", "Phục vụ", 0], ["Hồ Thanh Vy", "Thu ngân"]]
  .map(([HoTen, VaiTro, tt], i) => ({ MaNV: i + 1, HoTen, SDT: "09010000" + String(i + 1).padStart(2, "0"), Email: null, TenDangNhap: "nv" + (i + 1), VaiTro, TrangThaiLamViec: tt ?? 1 }));
const DB = [
  [1, "Trần Minh Khoa", "0901234567", 3, 18, 30, 4, "Đã xác nhận", "gần cửa sổ"], [2, "Lê Thu Trang", "0902345678", 7, 19, 0, 6, "Chờ xác nhận", null],
  [3, "Phạm Quốc Bảo", "0903456789", 2, 19, 30, 2, "Đã xác nhận", null], [4, "Võ Mỹ Linh", "0904567890", 5, 20, 0, 4, "Chờ xác nhận", null],
  [5, "Nguyễn Hải Nam", "0905678901", 6, 12, 0, 8, "Đã nhận bàn", null], [6, "Đỗ Gia Hân", "0906789012", 6, 11, 30, 2, "Không đến", null],
].map(([MaDat, HoTen, SDT, MaBan, h, m, SoKhach, TrangThai, YeuCau]) => ({ MaDat, MaKH: MaDat, HoTen, SDT, MaBan, TenBan: "Bàn " + MaBan, NgayGioDen: at(h, m), SoKhach, YeuCau, TrangThai }));

export function mockGet(url, params = {}) {
  const u = url.split("?")[0];
  if (u === "/mon-an") return MON;
  if (u === "/don-hang") return DH;
  if (u.startsWith("/don-hang/")) return DH.find((d) => d.MaDH === Number(u.split("/")[2]));
  if (u === "/dat-ban") return DB;
  if (u === "/nhan-vien") return NV;
  if (u === "/hoa-don") return [];
  if (u === "/bep/phieu-mon") return DH.filter((d) => d.TrangThai === "Đang phục vụ").flatMap((d) => d.chi_tiet.map((c) => ({ ...c, MaDH: d.MaDH, TenBan: d.MaBan ? "Bàn 0" + d.MaBan : "Mang đi", NgayGio: d.NgayGio })));
  if (u === "/bao-cao/doanh-thu") return params.theo === "ca"
    ? [row("Ca sáng", 8, 2100000, 1800000), row("Ca chiều", 10, 2400000, 3100000), row("Ca tối", 14, 700000, 2350000)]
    : [row("Thứ 2", 31, 4200000, 5100000), row("Thứ 3", 28, 3800000, 4400000), row("Thứ 4", 35, 5000000, 6200000), row("Thứ 5", 30, 4100000, 4900000), row("Thứ 6", 40, 5900000, 7600000), row("Thứ 7", 44, 6800000, 8900000), row("Chủ nhật", 32, 5200000, 7250000)];
  return undefined;
}
export const mockLogin = (b) => {
  const u = { quanly: ["Minh Quân", "Quản lý", 1], phucvu: ["Ngọc Anh", "Phục vụ", 2], bep: ["Văn Hùng", "Bếp", 3], thungan: ["Thu Hà", "Thu ngân", 4] }[b.TenDangNhap];
  return u && b.MatKhau === "123456" ? { access_token: "mock", token_type: "bearer", user: { MaNV: u[2], HoTen: u[0], VaiTro: u[1] } } : undefined;
};
