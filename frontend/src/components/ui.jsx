import { useCallback, useEffect, useState } from "react";
import api, { errMsg } from "../api/client";

export const vnd = (n) => (n ?? 0).toLocaleString("vi-VN") + "đ";
export const maDH = (n) => "DH" + String(n).padStart(3, "0");
export const maMon = (n) => "M" + String(n).padStart(3, "0");
export const maNV = (n) => "NV" + String(n).padStart(2, "0");
export const gio = (s) => new Date(s).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit", hour12: false });
export const ngay = (s) => new Date(s).toLocaleDateString("vi-VN");
export const homNay = (s) => new Date(s).toDateString() === new Date().toDateString();
export const tongDon = (dh) => (dh?.chi_tiet || []).reduce((s, c) => s + c.SoLuong * c.DonGia, 0);
export const isoNgay = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

/** Tải dữ liệu GET. path = null thì không tải. */
export function useApi(path) {
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const load = useCallback(() => {
    if (!path) return Promise.resolve();
    return api.get(path).then((r) => { setData(r.data); setErr(""); }).catch((e) => setErr(errMsg(e)));
  }, [path]);
  useEffect(() => { load(); }, [load]);
  return { data: data ?? [], raw: data, err, reload: load };
}

export const Stat = ({ label, value }) => (
  <div className="card stat"><span>{label}</span><b>{value}</b></div>
);

export function Tabs({ items, value, onChange }) {
  return items.map((it) => {
    const k = it.k ?? it, l = it.label ?? it;
    return <button key={k} className={value === k ? "on" : "out"} onClick={() => onChange(k)}>{l}</button>;
  });
}

const MAU = {
  gr: ["Đang phục vụ", "Đang bán", "Đã xác nhận", "Đã thanh toán", "Hoàn thành", "Đang làm việc", "Đã nhận bàn", "Đang chế biến", "Đã giao"],
  am: ["Đã đặt", "Chờ xác nhận", "Chờ thanh toán", "Tạm hết", "Chờ chế biến"],
  rd: ["Đã hủy", "Không đến", "Ngừng bán", "Nghỉ việc"],
};
export const Status = ({ s }) => {
  const c = Object.keys(MAU).find((k) => MAU[k].includes(s)) || "mu";
  return <span className={`st ${c}`}>● {s}</span>;
};

export function Modal({ title, onClose, children }) {
  return (
    <div className="modal-bg" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal"><h2>{title}</h2>{children}</div>
    </div>
  );
}

export const Field = ({ label, children }) => <div><label>{label}</label>{children}</div>;
export const Err = ({ msg }) => (msg ? <p className="err">{msg}</p> : null);

/** Chạy một thao tác ghi, hiện lỗi nghiệp vụ nếu có */
export const chay = async (fn, setErr, done) => {
  try { setErr(""); await fn(); done && (await done()); return true; }
  catch (e) { setErr(errMsg(e)); return false; }
};
