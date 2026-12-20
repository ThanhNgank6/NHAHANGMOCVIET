// Hình 13 – Giao diện sơ đồ bàn. Dữ liệu: GET /ban, /don-hang, /mon-an, /dat-ban
import { useState } from "react";
import { useNavigate, useOutletContext } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Err, Stat, Status, Tabs, chay, gio, homNay, maDH, tongDon, useApi, vnd } from "../components/ui";

export default function SoDoBan() {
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

  return (
    <div>
      <div className="bar"><Tabs items={tangs.map((t) => ({ k: t, label: t }))} value={tangHT} onChange={setTang} /></div>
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
        </div>
      </div>
    </div>
  );
}
