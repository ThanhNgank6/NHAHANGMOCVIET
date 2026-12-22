// Hình 13 – Giao diện sơ đồ bàn. Dữ liệu: GET /ban, /don-hang, /mon-an, /dat-ban
import { useState } from "react";
import { useNavigate, useOutletContext } from "react-router-dom";
import api, { errMsg } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Err, Field, Modal, Stat, Status, Tabs, chay, gio, homNay, maDH, tongDon, useApi, vnd } from "../components/ui";

function BanForm({ ban, onClose, onDone }) {
  const [f, setF] = useState({ TenBan: ban?.TenBan || "", ViTri: ban?.ViTri || "Tầng 1", SucChua: ban?.SucChua || 4 });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const luu = () => {
    const body = { ...f, SucChua: Number(f.SucChua) };
    chay(() => (ban ? api.put(`/ban/${ban.MaBan}`, body) : api.post("/ban", body)), setErr, onDone);
  };
  return (
    <Modal title={ban ? "Sửa bàn" : "Thêm bàn"} onClose={onClose}>
      <Field label="Tên bàn"><input value={f.TenBan} onChange={set("TenBan")} /></Field>
      <Field label="Vị trí"><input value={f.ViTri} onChange={set("ViTri")} /></Field>
      <Field label="Sức chứa"><input type="number" min="1" value={f.SucChua} onChange={set("SucChua")} /></Field>
      <Err msg={err} />
      <div className="bar" style={{ marginTop: 12, justifyContent: "flex-end" }}><button className="out" onClick={onClose}>Hủy</button><button onClick={luu}>Lưu</button></div>
    </Modal>
  );
}

export default function SoDoBan() {
  const [form, setForm] = useState(null); // null | "moi" | bàn đang sửa
  const nav = useNavigate();
  const { user } = useAuth();
  const { q } = useOutletContext();
  const bans = useApi("/ban");
  const dh = useApi("/don-hang");
  const mon = useApi("/mon-an");
  const dat = useApi("/dat-ban");
  const [tang, setTang] = useState("");
  const [selId, setSelId] = useState(null);
  const [err, setErr] = useState("");

  const tangs = [...new Set(bans.data.map((b) => b.ViTri))];
  const tangHT = tang || tangs[0];
  const ds = bans.data.filter((b) => b.ViTri === tangHT && b.TenBan.toLowerCase().includes(q));
  const sel = bans.data.find((b) => b.MaBan === selId);
  const tenMon = Object.fromEntries(mon.data.map((m) => [m.MaMon, m.TenMon]));

  const homNayDH = dh.data.filter((d) => homNay(d.NgayGio));
  const doanhThu = homNayDH.filter((d) => d.TrangThai === "Đã thanh toán").reduce((s, d) => s + tongDon(d), 0);
  const khach = dat.data.filter((d) => d.TrangThai === "Đã nhận bàn" && homNay(d.NgayGioDen)).reduce((s, d) => s + d.SoKhach, 0);
  const don = sel && dh.data.find((d) => d.MaBan === sel.MaBan && ["Đang phục vụ", "Chờ thanh toán"].includes(d.TrangThai));
  const laTN = ["Thu ngân", "Quản lý"].includes(user.VaiTro);
  const laPV = ["Phục vụ", "Quản lý"].includes(user.VaiTro);

  const giaiPhong = () => chay(() => api.patch(`/ban/${sel.MaBan}/trang-thai`, { TrangThai: "Trống" }), setErr, bans.reload);
// Chức năng xóa bàn - Phan Lê Mỹ Huyền
const [dangXoa, setDangXoa] = useState(false);

const xoaBan = async () => {
  if (!sel || dangXoa) return;

  // Chỉ quản lý được phép xóa bàn
  if (user.VaiTro !== "Quản lý") {
    setErr("Bạn không có quyền xóa bàn.");
    return;
  }

  // Kiểm tra trạng thái bàn
  if (sel.TrangThai !== "Trống") {
    setErr("Chỉ được xóa bàn trống.");
    return;
  }

  // Hiển thị hộp thoại xác nhận
  const xacNhan = window.confirm(
    'Bạn có chắc chắn muốn xóa ' +
    sel.TenBan +
    ' tại ' +
    sel.ViTri +
    ' không?'
  );

  if (!xacNhan) return;

  try {
    setDangXoa(true);
    setErr("");

    // Gọi API xóa bàn
    await api.delete(`/ban/${sel.MaBan}`);

    // Bỏ chọn bàn vừa xóa
    setSelId(null);

    // Tải lại danh sách bàn
    await bans.reload();

    window.alert("Xóa bàn thành công!");

  } catch (error) {
    setErr(errMsg(error));

  } finally {
    setDangXoa(false);
  }
};
  return (
    <div>
      <div className="bar"><Tabs items={tangs.map((t) => ({ k: t, label: t }))} value={tangHT} onChange={setTang} />{user.VaiTro === "Quản lý" && <button className="push" onClick={() => setForm("moi")}>+ Thêm bàn</button>}</div>
      <div className="stats">
        <Stat label="Doanh thu" value={vnd(doanhThu)} />
        <Stat label="Đơn hàng" value={homNayDH.length} />
        <Stat label="Đang phục vụ" value={bans.data.filter((b) => b.TrangThai === "Đang phục vụ").length} />
        <Stat label="Khách" value={khach} />
      </div>
      <Err msg={bans.err || err} />
      <div className="split">
        <div className="ban-grid">
          {ds.map((b) => (
            <button key={b.MaBan} className={`ban ${selId === b.MaBan ? "sel" : ""}`} onClick={() => setSelId(b.MaBan)}>
              <b>{b.TenBan}</b><small>{b.SucChua} chỗ</small><Status s={b.TrangThai} />
            </button>
          ))}
        </div>
        <div className="card detail">
          <h3>Chi tiết bàn</h3>
          {!sel && <p>Chọn một bàn để xem chi tiết.</p>}
          {sel && <p><b>{sel.TenBan} · {sel.TrangThai}</b></p>}
          {sel && don && (
            <>
              <p>Đơn {maDH(don.MaDH)} · {gio(don.NgayGio)}</p>
              {don.chi_tiet.map((c) => <p key={c.MaCTDH}>{c.SoLuong} × {tenMon[c.MaMon] || "Món #" + c.MaMon}</p>)}
              <p><b>Tạm tính: {vnd(tongDon(don))}</b></p>
            </>
          )}
          {sel && !don && sel.TrangThai !== "Trống" && <p>Chưa có đơn hàng cho bàn này.</p>}
          {sel && laPV && <button className="out wide" onClick={() => nav(don ? `/don-hang?sua=${don.MaDH}` : `/don-hang?ban=${sel.MaBan}`)}>+ Thêm món</button>}
          {sel && don && laTN && <button className="wide" onClick={() => nav(`/thanh-toan/${don.MaDH}`)}>Thanh toán</button>}
          {sel && laPV && sel.TrangThai !== "Trống" && <button className="out wide" onClick={giaiPhong}>Giải phóng bàn</button>}
          {sel && user.VaiTro === "Quản lý" && <button className="out wide" onClick={() => setForm(sel)}>Sửa bàn</button>}
          {/* Xóa bàn - Chỉ dành cho quản lý */}
          {sel && user.VaiTro === "Quản lý" && (<button
    type="button"
    className="out wide"
    onClick={xoaBan}
    disabled={
      dangXoa || sel.TrangThai !== "Trống"
    }
    style={{
      color: "#b42318",
      borderColor: "#e8b4b4",
      marginTop: "12px",
      cursor:
        dangXoa || sel.TrangThai !== "Trống"
          ? "not-allowed"
          : "pointer",
      opacity:
        dangXoa || sel.TrangThai !== "Trống"
          ? 0.5
          : 1
    }}
  >
    {dangXoa ? "Đang xóa..." : "Xóa bàn"}
  </button>
)}
        </div>
      </div>
      {form && <BanForm ban={form === "moi" ? null : form} onClose={() => setForm(null)} onDone={() => { setForm(null); bans.reload(); }} />}
    </div>
  );
}