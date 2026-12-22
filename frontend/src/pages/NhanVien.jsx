// Hình 19 (danh sách) + Hình 20 (phân quyền) – UC09. API: GET/POST /nhan-vien, PATCH /{id}/vai-tro, PATCH /{id}/nghi-viec
import { useState } from "react";
import { useOutletContext } from "react-router-dom";
import api from "../api/client";
import { Err, Field, Modal, Stat, Status, Tabs, chay, maNV, useApi } from "../components/ui";

const VAI_TRO = ["Quản lý", "Phục vụ", "Bếp", "Thu ngân"];
const QUYEN = { "Quản lý": "toàn bộ chức năng", "Phục vụ": "sơ đồ bàn, đặt bàn, gọi món", "Bếp": "bếp, báo món tạm hết", "Thu ngân": "hóa đơn, thanh toán" };

function FormNV({ nv, onClose, onDone }) {
  const [f, setF] = useState({ TenNV: nv?.TenNV || "", SDT: nv?.SDT || "", TenDangNhap: nv?.TenDangNhap || "", MatKhau: "", VaiTro: nv?.VaiTro || "Phục vụ" });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  return (
    <Modal title={nv ? "Sửa nhân viên" : "Thêm nhân viên"}onClose={onClose}>
      <Field label="Họ tên"><input value={f.TenNV} onChange={set("TenNV")} /></Field>
      <Field label="Số điện thoại"><input value={f.SDT} onChange={set("SDT")} /></Field>
      <Field label="Tên đăng nhập"><input value={f.TenDangNhap} onChange={set("TenDangNhap")} /></Field>
      <Field label={nv ? "Mật khẩu mới (bắt buộc, tối thiểu 6 ký tự)" : "Mật khẩu (tối thiểu 6 ký tự)"}><input type="password" value={f.MatKhau} onChange={set("MatKhau")} /></Field>
      <Field label="Vai trò"><select value={f.VaiTro} onChange={set("VaiTro")}>{VAI_TRO.map((v) => <option key={v}>{v}</option>)}</select></Field>
      <Err msg={err} />
      <div className="bar" style={{ marginTop: 12, justifyContent: "flex-end" }}>
        <button className="out" onClick={onClose}>Hủy</button>
        <button onClick={() => chay(() => (nv ? api.put(`/nhan-vien/${nv.MaNV}`, f) : api.post("/nhan-vien", f)), setErr, onDone)}>Lưu</button>
      </div>
    </Modal>
  );
}

export default function NhanVien() {
  const { q } = useOutletContext();
  const nv = useApi("/nhan-vien");
  const [tab, setTab] = useState("Danh sách");
  const [them, setThem] = useState(false);
  const [sua, setSua] = useState(null);
  const [selId, setSelId] = useState(null);
  const [vt, setVt] = useState("");
  const [err, setErr] = useState("");
  const ds = nv.data.filter((n) => (n.TenNV + n.SDT + n.VaiTro).toLowerCase().includes(q));
  const cur = nv.data.find((n) => n.MaNV === selId);
  const trangThai = (n) => (n.TrangThaiLamViec === 1 ? "Đang làm việc" : "Nghỉ việc");
  const chonNV = (n) => { setSelId(n.MaNV); setVt(n.VaiTro); };
  const dem = (v) => nv.data.filter((n) => n.VaiTro === v).length;

  return (
    <div>
      <div className="bar">
        <Tabs items={["Danh sách", "Phân quyền"]} value={tab} onChange={setTab} />
        {tab === "Danh sách" && <button className="push" onClick={() => setThem(true)}>+ Thêm nhân viên</button>}
      </div>
      {tab === "Danh sách" && (
        <div className="stats">
          <Stat label="Tổng" value={nv.data.length} /><Stat label="Phục vụ" value={dem("Phục vụ")} /><Stat label="Bếp" value={dem("Bếp")} /><Stat label="Thu ngân" value={dem("Thu ngân")} />
        </div>
      )}
      <Err msg={nv.err || err} />
      {tab === "Danh sách" ? (
        <div className="card tbl">
          <table>
            <thead><tr><th>Mã NV</th><th>Họ tên</th><th>Vai trò</th><th>SĐT</th><th>Trạng thái</th></tr></thead>
            <tbody>{ds.map((n) => <tr key={n.MaNV}><td>{maNV(n.MaNV)}</td><td>{n.TenNV}</td><td>{n.VaiTro}</td><td>{n.SDT}</td><td>{trangThai(n)}</td></tr>)}</tbody>
          </table>
        </div>
      ) : (
        <div className="split">
          <div className="card tbl">
            <table>
              <thead><tr><th>Nhân viên</th><th>Vai trò</th><th>Trạng thái</th></tr></thead>
              <tbody>{ds.map((n) => (
                <tr key={n.MaNV} className={`row ${n.MaNV === selId ? "sel" : ""}`} onClick={() => chonNV(n)}>
                  <td>{n.TenNV}</td><td>{n.VaiTro}</td><td><Status s={trangThai(n)} /></td>
                </tr>))}</tbody>
            </table>
          </div>
          <div className="card detail">
            <h3>Vai trò</h3>
            {!cur && <p>Chọn một nhân viên để phân quyền.</p>}
            {cur && (
              <>
                <p>Đang chọn: <b>{cur.TenNV}</b></p>
                {VAI_TRO.map((v) => (
                  <p key={v}><label style={{ display: "flex", gap: 8, margin: 0, color: "inherit", fontSize: 13 }}>
                    <input type="radio" style={{ width: "auto" }} checked={vt === v} onChange={() => setVt(v)} />{v}</label></p>
                ))}
                <p>Quyền: {QUYEN[vt]}</p>
                <button className="out wide" onClick={() => setSua(cur)}>Sửa thông tin</button>
                <button className="out wide" onClick={() => setSelId(null)}>Hủy</button>
                <button className="wide" disabled={vt === cur.VaiTro} onClick={() => chay(() => api.patch(`/nhan-vien/${cur.MaNV}/vai-tro`, { VaiTro: vt }), setErr, nv.reload)}>Lưu phân quyền</button>
                {cur.TrangThaiLamViec === 1 && <button className="danger wide" onClick={() => window.confirm(`Cho ${cur.TenNV} nghỉ việc?`) && chay(() => api.patch(`/nhan-vien/${cur.MaNV}/nghi-viec`), setErr, nv.reload)}>Cho nghỉ việc</button>}
              </>
            )}
          </div>
        </div>
      )}
      {them && <FormNV onClose={() => setThem(false)} onDone={() => { setThem(false); nv.reload(); }} />}
            {sua && <FormNV nv={sua} onClose={() => setSua(null)} onDone={() => { setSua(null); setSelId(null); nv.reload(); }} />}
    </div>
  );
}
