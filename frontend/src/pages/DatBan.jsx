// Hình 17 – Giao diện đặt bàn (UC01). API: GET/POST /dat-ban, PUT /{id}, PATCH /{id}/xac-nhan|nhan-ban|huy|khong-den
import { useState } from "react";
import { useOutletContext } from "react-router-dom";
import api from "../api/client";
import { Err, Field, Modal, Stat, Status, Tabs, chay, gio, ngay, useApi } from "../components/ui";

const local = (s) => { const d = s ? new Date(s) : new Date(Date.now() + 3600e3); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 16); };

function DatForm({ dat, bans, onClose, onDone }) {
  const [f, setF] = useState({ HoTen: dat?.HoTen || "", SDT: dat?.SDT || "", MaBan: dat?.MaBan || "", NgayGioDen: local(dat?.NgayGioDen), SoKhach: dat?.SoKhach || 2, YeuCau: dat?.YeuCau || "" });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const luu = () => {
    if (!f.MaBan) return setErr("Hãy chọn bàn");
    const body = { ...f, MaBan: Number(f.MaBan), SoKhach: Number(f.SoKhach), NgayGioDen: f.NgayGioDen, YeuCau: f.YeuCau || null };
    chay(() => (dat ? api.put(`/dat-ban/${dat.MaDB}`, body) : api.post("/dat-ban", body)), setErr, onDone);
  };
  return (
    <Modal title={dat ? "Chỉnh sửa đặt bàn" : "Tạo đặt bàn"} onClose={onClose}>
      <Field label="Họ tên khách"><input value={f.HoTen} onChange={set("HoTen")} /></Field>
      <Field label="Số điện thoại (10 số, bắt đầu bằng 0)"><input value={f.SDT} onChange={set("SDT")} /></Field>
      <Field label="Ngày giờ đến"><input type="datetime-local" value={f.NgayGioDen} onChange={set("NgayGioDen")} /></Field>
      <Field label="Số khách"><input type="number" min="1" value={f.SoKhach} onChange={set("SoKhach")} /></Field>
      <Field label="Bàn"><select value={f.MaBan} onChange={set("MaBan")}>
        <option value="">-- Chọn bàn --</option>
        {bans.map((b) => <option key={b.MaBan} value={b.MaBan}>{b.TenBan} · {b.SucChua} chỗ · {b.ViTri}</option>)}
      </select></Field>
      <Field label="Yêu cầu"><input value={f.YeuCau} onChange={set("YeuCau")} /></Field>
      <Err msg={err} />
      <div className="bar" style={{ marginTop: 12, justifyContent: "flex-end" }}><button className="out" onClick={onClose}>Hủy</button><button onClick={luu}>Lưu</button></div>
    </Modal>
  );
}

export default function DatBan() {
  const { q } = useOutletContext();
  const dat = useApi("/dat-ban");
  const bans = useApi("/ban");
  const [loc, setLoc] = useState("Tất cả");
  const [selId, setSelId] = useState(null);
  const [form, setForm] = useState(null); // null | "moi" | đặt bàn (sửa)
  const [err, setErr] = useState("");
  const tenBan = Object.fromEntries(bans.data.map((b) => [b.MaBan, b.TenBan]));
  const ban = (d) => d.TenBan || tenBan[d.MaBan] || "Bàn " + d.MaBan;
  const dem = (tt) => dat.data.filter((d) => d.TrangThai === tt).length;
  const ds = dat.data.filter((d) => (loc === "Tất cả" || d.TrangThai === loc) && ((d.HoTen || "") + (d.SDT || "") + ban(d)).toLowerCase().includes(q));
  const cur = dat.data.find((d) => d.MaDB === selId);
  const doi = (hanhDong, body) => chay(() => api.patch(`/dat-ban/${cur.MaDB}/${hanhDong}`, body), setErr, dat.reload);

  return (
    <div>
      <div className="stats">
        <Stat label="Lượt đặt" value={dat.data.length} /><Stat label="Chờ xác nhận" value={dem("Chờ xác nhận")} />
        <Stat label="Đã xác nhận" value={dem("Đã xác nhận")} /><Stat label="Không đến" value={dem("Không đến")} />
      </div>
      <div className="bar">
        <Tabs items={["Tất cả", "Chờ xác nhận", "Đã xác nhận"]} value={loc} onChange={setLoc} />
        <button className="push" onClick={() => setForm("moi")}>+ Tạo đặt bàn</button>
      </div>
      <Err msg={dat.err || err} />
      <div className="split">
        <div className="card tbl">
          <table>
            <thead><tr><th>Khách hàng</th><th>Giờ đến</th><th>Số khách</th><th>Bàn</th><th>Trạng thái</th></tr></thead>
            <tbody>
              {ds.map((d) => (
                <tr key={d.MaDB} className={`row ${d.MaDB === selId ? "sel" : ""}`} onClick={() => setSelId(d.MaDB)}>
                  <td>{d.HoTen || "Khách #" + d.MaKH}</td><td>{gio(d.NgayGioDen)}</td><td>{d.SoKhach}</td><td>{ban(d)}</td><td><Status s={d.TrangThai} /></td>
                </tr>
              ))}
              {!ds.length && <tr><td colSpan="5">Chưa có lượt đặt bàn.</td></tr>}
            </tbody>
          </table>
        </div>
        <div className="card detail">
          <h3>Chi tiết đặt bàn</h3>
          {!cur && <p>Chọn một lượt đặt để xem chi tiết.</p>}
          {cur && (
            <>
              <p><b>{cur.HoTen || "Khách #" + cur.MaKH}</b></p>
              {cur.SDT && <p>SĐT: {cur.SDT}</p>}
              <p>Giờ đến: {gio(cur.NgayGioDen)}, {ngay(cur.NgayGioDen)}</p>
              <p>Số khách: {cur.SoKhach}</p><p>Bàn: {ban(cur)}</p>
              {cur.YeuCau && <p>Yêu cầu: {cur.YeuCau}</p>}
              {cur.LyDoHuy && <p>Lý do hủy: {cur.LyDoHuy}</p>}
              <p>Trạng thái: <Status s={cur.TrangThai} /></p>
              {cur.TrangThai === "Chờ xác nhận" && <button className="wide" onClick={() => doi("xac-nhan")}>Xác nhận</button>}
              {cur.TrangThai === "Đã xác nhận" && <button className="wide" onClick={() => doi("nhan-ban")}>Nhận bàn</button>}
              {cur.TrangThai === "Đã xác nhận" && <button className="out wide" onClick={() => doi("khong-den")}>Báo không đến</button>}
              {["Chờ xác nhận", "Đã xác nhận"].includes(cur.TrangThai) && (
                <>
                  <button className="out wide" onClick={() => setForm(cur)}>Chỉnh sửa</button>
                  <button className="danger wide" onClick={() => doi("huy", { LyDo: window.prompt("Lý do hủy (có thể bỏ trống):") || null })}>Hủy đặt bàn</button>
                </>
              )}
            </>
          )}
        </div>
      </div>
      {form && <DatForm dat={form === "moi" ? null : form} bans={bans.data} onClose={() => setForm(null)} onDone={() => { setForm(null); dat.reload(); }} />}
    </div>
  );
}
