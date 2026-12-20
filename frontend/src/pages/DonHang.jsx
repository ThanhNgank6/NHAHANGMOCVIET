// Hình 14 – Giao diện đơn hàng (UC02). API: GET/POST /don-hang, POST /{id}/chi-tiet, PUT/DELETE /chi-tiet/{id}, PATCH /{id}/huy
import { useEffect, useState } from "react";
import { useNavigate, useOutletContext, useSearchParams } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Err, Field, Modal, Stat, Status, Tabs, chay, gio, homNay, maDH, tongDon, useApi, vnd } from "../components/ui";

function TaoDon({ bans, mons, preBan, onClose, onDone }) {
  const [ht, setHt] = useState("Tại bàn");
  const [maBan, setMaBan] = useState(preBan || "");
  const [ten, setTen] = useState("");
  const [sdt, setSdt] = useState("");
  const [sl, setSl] = useState({});
  const [err, setErr] = useState("");
  const dat = (id, d) => setSl((s) => ({ ...s, [id]: Math.max(0, (s[id] || 0) + d) }));

  const luu = () => {
    const ChiTiet = Object.entries(sl).filter(([, v]) => v > 0).map(([k, v]) => ({ MaMon: Number(k), SoLuong: v }));
    if (!ChiTiet.length) return setErr("Đơn hàng phải có ít nhất một món (RB8)");
    if (ht === "Tại bàn" && !maBan) return setErr("Hãy chọn bàn");
    if (ht === "Mang đi" && (!ten || !sdt)) return setErr("Đơn mang đi cần tên và số điện thoại người nhận");
    const body = { HinhThuc: ht, MaBan: ht === "Tại bàn" ? Number(maBan) : null, TenNguoiNhan: ht === "Mang đi" ? ten : null, SDTNguoiNhan: ht === "Mang đi" ? sdt : null, ChiTiet };
    chay(() => api.post("/don-hang", body), setErr, onDone);
  };
  return (
    <Modal title="Tạo đơn" onClose={onClose}>
      <div className="bar" style={{ marginTop: 8 }}><Tabs items={["Tại bàn", "Mang đi"]} value={ht} onChange={setHt} /></div>
      {ht === "Tại bàn" ? (
        <Field label="Bàn"><select value={maBan} onChange={(e) => setMaBan(e.target.value)}>
          <option value="">-- Chọn bàn --</option>
          {bans.map((b) => <option key={b.MaBan} value={b.MaBan}>{b.TenBan} ({b.TrangThai})</option>)}
        </select></Field>
      ) : (
        <>
          <Field label="Tên người nhận"><input value={ten} onChange={(e) => setTen(e.target.value)} /></Field>
          <Field label="Số điện thoại"><input value={sdt} onChange={(e) => setSdt(e.target.value)} /></Field>
        </>
      )}
      <label>Món (chỉ hiện món đang bán – RB9)</label>
      <table><tbody>
        {mons.filter((m) => m.TrangThaiPhucVu === "Đang bán").map((m) => (
          <tr key={m.MaMon}><td>{m.TenMon}</td><td>{vnd(m.DonGia)}</td>
            <td><div className="stepper"><button className="out sm" onClick={() => dat(m.MaMon, -1)}>−</button><b>{sl[m.MaMon] || 0}</b><button className="out sm" onClick={() => dat(m.MaMon, 1)}>+</button></div></td></tr>
        ))}
      </tbody></table>
      <Err msg={err} />
      <div className="bar push" style={{ marginTop: 12, justifyContent: "flex-end" }}><button className="out" onClick={onClose}>Hủy</button><button onClick={luu}>Lưu đơn</button></div>
    </Modal>
  );
}

export default function DonHang() {
  const nav = useNavigate();
  const { user } = useAuth();
  const { q } = useOutletContext();
  const [sp, setSp] = useSearchParams();
  const dh = useApi("/don-hang");
  const bans = useApi("/ban");
  const mon = useApi("/mon-an");
  const [loc, setLoc] = useState("Tất cả");
  const [selId, setSelId] = useState(Number(sp.get("sua")) || null);
  const [tao, setTao] = useState(!!sp.get("ban"));
  const [sua, setSua] = useState(!!sp.get("sua"));
  const [monThem, setMonThem] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => { if (sp.get("ban") || sp.get("sua")) setSp({}, { replace: true }); }, []); // eslint-disable-line

  const laPV = ["Phục vụ", "Quản lý"].includes(user.VaiTro);
  const laTN = ["Thu ngân", "Quản lý"].includes(user.VaiTro);
  const tenBan = Object.fromEntries(bans.data.map((b) => [b.MaBan, b.TenBan]));
  const tenMon = Object.fromEntries(mon.data.map((m) => [m.MaMon, m.TenMon]));
  const khach = (d) => (d.MaBan ? tenBan[d.MaBan] || "Bàn " + d.MaBan : d.TenNguoiNhan ? `Mang đi · ${d.TenNguoiNhan}` : "Mang đi");

  const hn = dh.data.filter((d) => homNay(d.NgayGio));
  const cts = hn.flatMap((d) => d.chi_tiet);
  const ds = dh.data.filter((d) => (loc === "Tất cả" || d.HinhThuc === loc) && (maDH(d.MaDH) + khach(d)).toLowerCase().includes(q))
    .sort((a, b) => b.MaDH - a.MaDH);
  const cur = dh.data.find((d) => d.MaDH === selId) || null;
  const mo = cur && !["Đã thanh toán", "Đã hủy"].includes(cur.TrangThai);
  const lam = (fn) => chay(fn, setErr, dh.reload);

  return (
    <div>
      <div className="stats">
        <Stat label="Đơn hôm nay" value={hn.length} />
        <Stat label="Chờ chế biến" value={cts.filter((c) => c.TrangThaiCheBien === "Chờ chế biến").length} />
        <Stat label="Đang chế biến" value={cts.filter((c) => c.TrangThaiCheBien === "Đang chế biến").length} />
        <Stat label="Hoàn thành" value={cts.filter((c) => ["Hoàn thành", "Đã giao"].includes(c.TrangThaiCheBien)).length} />
      </div>
      <div className="bar">
        <Tabs items={["Tất cả", "Tại bàn", "Mang đi"]} value={loc} onChange={setLoc} />
        {laPV && <button className="push" onClick={() => setTao(true)}>+ Tạo đơn</button>}
      </div>
      <Err msg={dh.err || err} />
      <div className="split">
        <div className="card tbl">
          <table>
            <thead><tr><th>Mã đơn</th><th>Khách/Bàn</th><th>Giờ</th><th>Trạng thái</th><th>Tổng tiền</th></tr></thead>
            <tbody>
              {ds.map((d) => (
                <tr key={d.MaDH} className={`row ${d.MaDH === selId ? "sel" : ""}`} onClick={() => { setSelId(d.MaDH); setSua(false); }}>
                  <td>{maDH(d.MaDH)}</td><td>{khach(d)}</td><td>{gio(d.NgayGio)}</td><td><Status s={d.TrangThai} /></td><td>{vnd(tongDon(d))}</td>
                </tr>
              ))}
              {!ds.length && <tr><td colSpan="5">Chưa có đơn hàng.</td></tr>}
            </tbody>
          </table>
        </div>
        <div className="card detail">
          <h3>Chi tiết đơn</h3>
          {!cur && <p>Chọn một đơn để xem chi tiết.</p>}
          {cur && (
            <>
              <p><b>{maDH(cur.MaDH)} · {cur.HinhThuc} · {khach(cur)}</b></p>
              {cur.chi_tiet.map((c) => (
                <div key={c.MaCT} className="kv">
                  <span>{sua ? (
                    <input type="number" min="1" defaultValue={c.SoLuong} style={{ width: 54, padding: 2 }}
                      onBlur={(e) => Number(e.target.value) !== c.SoLuong && lam(() => api.put(`/don-hang/chi-tiet/${c.MaCT}`, { SoLuong: Number(e.target.value), YeuCauRieng: c.YeuCauRieng }))} />
                  ) : c.SoLuong} × {tenMon[c.MaMon] || "Món #" + c.MaMon}{c.YeuCauRieng ? ` (${c.YeuCauRieng})` : ""}</span>
                  <span>{sua ? <button className="danger sm" onClick={() => lam(() => api.delete(`/don-hang/chi-tiet/${c.MaCT}`))}>Xóa</button> : vnd(c.SoLuong * c.DonGia)}</span>
                </div>
              ))}
              {sua && (
                <div className="bar" style={{ marginTop: 8 }}>
                  <select value={monThem} onChange={(e) => setMonThem(e.target.value)} style={{ flex: 1 }}>
                    <option value="">+ Thêm món…</option>
                    {mon.data.filter((m) => m.TrangThaiPhucVu === "Đang bán").map((m) => <option key={m.MaMon} value={m.MaMon}>{m.TenMon}</option>)}
                  </select>
                  <button className="sm" disabled={!monThem} onClick={() => lam(async () => { await api.post(`/don-hang/${cur.MaDH}/chi-tiet`, { MaMon: Number(monThem), SoLuong: 1 }); setMonThem(""); })}>Thêm</button>
                </div>
              )}
              <p><b>Tạm tính: {vnd(tongDon(cur))}</b></p>
              {mo && laPV && <button className="out wide" onClick={() => setSua(!sua)}>{sua ? "Xong" : "Sửa đơn"}</button>}
              {mo && laPV && <button className="danger wide" onClick={() => lam(() => api.patch(`/don-hang/${cur.MaDH}/huy`))}>Hủy đơn</button>}
              {mo && laTN && <button className="wide" onClick={() => nav(`/thanh-toan/${cur.MaDH}`)}>Thanh toán</button>}
            </>
          )}
        </div>
      </div>
      {tao && <TaoDon bans={bans.data} mons={mon.data} preBan={sp.get("ban") || new URLSearchParams(window.location.search).get("ban") || ""} onClose={() => setTao(false)} onDone={() => { setTao(false); dh.reload(); }} />}
    </div>
  );
}
