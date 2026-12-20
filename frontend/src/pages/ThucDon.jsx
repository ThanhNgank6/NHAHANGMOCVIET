// Hình 15 (Thực đơn) + Hình 16 (Bếp) – UC08, UC04, UC05
// API: GET/POST/PUT/DELETE /mon-an, PATCH /mon-an/{id}/trang-thai, GET /bep/phieu-mon, PATCH /bep/chi-tiet/{id}/tiep-nhan|trang-thai
import { useState } from "react";
import { useOutletContext } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Err, Field, Modal, Stat, Status, Tabs, chay, gio, maMon, useApi, vnd } from "../components/ui";

function MonForm({ mon, maTD, onClose, onDone }) {
  const [f, setF] = useState({ TenMon: mon?.TenMon || "", DonGia: mon?.DonGia || "", NhomMon: mon?.NhomMon || "" });
  const [err, setErr] = useState("");
  const luu = () => {
    const body = { MaTD: mon?.MaTD ?? maTD, TenMon: f.TenMon, DonGia: Number(f.DonGia), NhomMon: f.NhomMon || null };
    chay(() => (mon ? api.put(`/mon-an/${mon.MaMon}`, body) : api.post("/mon-an", body)), setErr, onDone);
  };
  return (
    <Modal title={mon ? "Sửa món" : "Thêm món"} onClose={onClose}>
      <Field label="Tên món"><input value={f.TenMon} onChange={(e) => setF({ ...f, TenMon: e.target.value })} /></Field>
      <Field label="Giá (đồng)"><input type="number" min="1" value={f.DonGia} onChange={(e) => setF({ ...f, DonGia: e.target.value })} /></Field>
      <Field label="Nhóm món"><input value={f.NhomMon} onChange={(e) => setF({ ...f, NhomMon: e.target.value })} /></Field>
      <Err msg={err} />
      <div className="bar" style={{ marginTop: 12, justifyContent: "flex-end" }}><button className="out" onClick={onClose}>Hủy</button><button onClick={luu}>Lưu</button></div>
    </Modal>
  );
}

function TabThucDon({ mon, laQL, q }) {
  const [form, setForm] = useState(null); // null | {} (thêm) | mon (sửa)
  const [err, setErr] = useState("");
  const ds = mon.data.filter((m) => m.TenMon.toLowerCase().includes(q));
  const dem = (tt) => mon.data.filter((m) => m.TrangThaiPhucVu === tt).length;
  const nhom = {};
  mon.data.forEach((m) => { const k = m.NhomMon || "Chưa phân nhóm"; nhom[k] = (nhom[k] || 0) + 1; });
  const lam = (fn) => chay(fn, setErr, mon.reload);

  return (
    <div>
      <div className="bar">{laQL && <button className="push" onClick={() => setForm({})}>+ Thêm món</button>}</div>
      <div className="stats">
        <Stat label="Tổng món" value={mon.data.length} /><Stat label="Đang bán" value={dem("Đang bán")} />
        <Stat label="Tạm hết" value={dem("Tạm hết")} /><Stat label="Ngừng bán" value={dem("Ngừng bán")} />
      </div>
      <Err msg={mon.err || err} />
      <div className="split">
        <div className="card tbl">
          <table>
            <thead><tr><th>Mã</th><th>Tên món</th><th>Nhóm</th><th>Giá</th><th>Trạng thái</th>{laQL && <th />}</tr></thead>
            <tbody>
              {ds.map((m) => (
                <tr key={m.MaMon}>
                  <td>{maMon(m.MaMon)}</td><td>{m.TenMon}</td><td>{m.NhomMon || "—"}</td><td>{vnd(m.DonGia)}</td>
                  <td>{laQL ? (
                    <select value={m.TrangThaiPhucVu} style={{ padding: 3 }} onChange={(e) => lam(() => api.patch(`/mon-an/${m.MaMon}/trang-thai`, { TrangThaiPhucVu: e.target.value }))}>
                      {["Đang bán", "Tạm hết", "Ngừng bán"].map((t) => <option key={t}>{t}</option>)}
                    </select>) : <Status s={m.TrangThaiPhucVu} />}</td>
                  {laQL && <td style={{ whiteSpace: "nowrap" }}><button className="out sm" onClick={() => setForm(m)}>Sửa</button>{" "}
                    <button className="danger sm" onClick={() => window.confirm(`Xóa món "${m.TenMon}"?`) && lam(() => api.delete(`/mon-an/${m.MaMon}`))}>Xóa</button></td>}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="card detail">
          <h3>Nhóm món</h3>
          {Object.entries(nhom).map(([k, v]) => <p key={k}>{k} ({v})</p>)}
        </div>
      </div>
      {form && <MonForm mon={form.MaMon ? form : null} maTD={mon.data[0]?.MaTD ?? 1} onClose={() => setForm(null)} onDone={() => { setForm(null); mon.reload(); }} />}
    </div>
  );
}

function TabBep({ mon }) {
  const phieu = useApi("/bep/phieu-mon");
  const [err, setErr] = useState("");
  const [hetMon, setHetMon] = useState(false);
  const [chon, setChon] = useState("");
  const ten = Object.fromEntries(mon.data.map((m) => [m.MaMon, m.TenMon]));
  const lam = (fn) => chay(fn, setErr, phieu.reload);
  const cot = [
    ["Chờ chế biến", "Bắt đầu", (c) => api.patch(`/bep/chi-tiet/${c.MaCTDH}/tiep-nhan`)],
    ["Đang chế biến", "Hoàn thành", (c) => api.patch(`/bep/chi-tiet/${c.MaCTDH}/trang-thai`, { TrangThaiCheBien: "Hoàn thành" })],
    ["Hoàn thành", "Đã giao", (c) => api.patch(`/bep/chi-tiet/${c.MaCTDH}/trang-thai`, { TrangThaiCheBien: "Đã giao" })],
  ];
  const tamHet = mon.data.filter((m) => m.TrangThaiPhucVu === "Tạm hết");
  return (
    <div className="split" style={{ marginTop: 12 }}>
      <div>
        <Err msg={phieu.err || err} />
        <div className="kanban">
          {cot.map(([tt, nut, fn]) => (
            <div key={tt}>
              <h3>{tt}</h3>
              {phieu.data.filter((c) => c.TrangThaiCheBien === tt).map((c) => (
                <div className="card" key={c.MaCTDH}>
                  <b>Phiếu món</b>
                  <p style={{ margin: "8px 0 2px" }}>{c.SoLuong} × {ten[c.MaMon] || "Món #" + c.MaMon}</p>
                  <small>{c.TenBan || "Đơn " + c.MaDH}{c.NgayGio ? " · " + gio(c.NgayGio) : ""}{c.YeuCauRieng ? " · " + c.YeuCauRieng : ""}</small>
                  <button className="wide" onClick={() => lam(() => fn(c))}>{nut}</button>
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
      <div className="card detail">
        <h3>Tình trạng món</h3>
        <p>● Đang bán: {mon.data.filter((m) => m.TrangThaiPhucVu === "Đang bán").length}</p>
        <p>● Tạm hết: {tamHet.length}</p>
        {tamHet.map((m) => <p key={m.MaMon}>– {m.TenMon}</p>)}
        <p>● Ngừng bán: {mon.data.filter((m) => m.TrangThaiPhucVu === "Ngừng bán").length}</p>
        <button className="wide" onClick={() => setHetMon(true)}>Báo tạm hết</button>
      </div>
      {hetMon && (
        <Modal title="Báo món tạm hết" onClose={() => setHetMon(false)}>
          <Field label="Món"><select value={chon} onChange={(e) => setChon(e.target.value)}>
            <option value="">-- Chọn món --</option>
            {mon.data.filter((m) => m.TrangThaiPhucVu === "Đang bán").map((m) => <option key={m.MaMon} value={m.MaMon}>{m.TenMon}</option>)}
          </select></Field>
          <div className="bar" style={{ marginTop: 12, justifyContent: "flex-end" }}>
            <button className="out" onClick={() => setHetMon(false)}>Hủy</button>
            <button disabled={!chon} onClick={async () => { if (await chay(() => api.patch(`/mon-an/${chon}/trang-thai`, { TrangThaiPhucVu: "Tạm hết" }), setErr, mon.reload)) setHetMon(false); }}>Xác nhận</button>
          </div>
        </Modal>
      )}
    </div>
  );
}

export default function ThucDon() {
  const { user } = useAuth();
  const { q } = useOutletContext();
  const mon = useApi("/mon-an");
  const laQL = user.VaiTro === "Quản lý";
  const coBep = ["Bếp", "Quản lý"].includes(user.VaiTro);
  const [tab, setTab] = useState(user.VaiTro === "Bếp" ? "Bếp" : "Thực đơn");
  return (
    <div>
      {coBep && <div className="bar"><Tabs items={["Thực đơn", "Bếp"]} value={tab} onChange={setTab} /></div>}
      {tab === "Thực đơn" ? <TabThucDon mon={mon} laQL={laQL} q={q} /> : <TabBep mon={mon} />}
    </div>
  );
}
