import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const P = {
  ban: "M4 10h16v4H4zM6 14v5M18 14v5M7 10V6h10v4",
  don: "M7 3h10a1 1 0 011 1v16l-3-2-3 2-3-2-3 2V4a1 1 0 011-1zM9 8h6M9 12h6",
  mon: "M7 3v8a2 2 0 002 2v8M11 3v8M5 3v8M17 3c-2 2-2 6 0 8v10",
  lich: "M4 6h16v14H4zM4 10h16M8 3v4M16 3v4",
  bc: "M5 20V10M12 20V4M19 20v-7",
  nv: "M9 11a3 3 0 100-6 3 3 0 000 6zM3 20c0-3 3-5 6-5s6 2 6 5M17 11a3 3 0 000-6M21 20c0-2-1.5-3.5-3.5-4.3",
  out: "M10 4H5v16h5M15 8l4 4-4 4M9 12h10",
};
export const Icon = ({ n, size = 16 }) => (
  <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d={P[n]} /></svg>
);

// Menu theo Hình 13–20; roles = vai trò được thấy (Quản lý thấy tất cả – RB17)
export const MENU = [
  { to: "/ban", label: "Sơ đồ bàn", icon: "ban", roles: ["Phục vụ", "Thu ngân"] },
  { to: "/don-hang", label: "Đơn hàng", icon: "don", roles: ["Phục vụ", "Thu ngân"] },
  { to: "/thuc-don", label: "Thực đơn và bếp", icon: "mon", roles: ["Phục vụ", "Bếp"] },
  { to: "/dat-ban", label: "Đặt bàn", icon: "lich", roles: ["Phục vụ"] },
  { to: "/bao-cao", label: "Báo cáo", icon: "bc", roles: [] },
  { to: "/nhan-vien", label: "Nhân viên", icon: "nv", roles: [] },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const { pathname } = useLocation();
  const [q, setQ] = useState("");
  const [mock, setMock] = useState(false);
  useEffect(() => { const f = () => setMock(true); window.addEventListener("mock-used", f); return () => window.removeEventListener("mock-used", f); }, []);

  const items = MENU.filter((m) => user.VaiTro === "Quản lý" || m.roles.includes(user.VaiTro));
  const title = pathname.startsWith("/thanh-toan") ? "Thanh toán" : MENU.find((m) => pathname.startsWith(m.to))?.label || "";

  return (
    <div className="app">
      <aside className="side">
        <div className="brand"><Icon n="mon" size={20} /> MỘC VIỆT</div>
        {items.map((m) => (
          <NavLink key={m.to} to={m.to} className={({ isActive }) => (isActive ? "active" : "")}><Icon n={m.icon} />{m.label}</NavLink>
        ))}
        <div className="spacer" />
        <button className="logout" onClick={() => { logout(); nav("/login"); }}><Icon n="out" />Đăng xuất</button>
      </aside>
      <div className="main">
        <header className="top">
          <h1>{title}</h1>
          <input placeholder="Tìm bàn, đơn hàng, khách hàng..." value={q} onChange={(e) => setQ(e.target.value)} />
          <div className="me">{user.HoTen} · {user.VaiTro}</div>
        </header>
        {mock && <div className="banner">Đang hiển thị dữ liệu mẫu vì backend chưa cài đặt hoặc chưa chạy. Khi API hoạt động, dữ liệu thật sẽ tự thay thế.</div>}
        <main className="content"><Outlet context={{ q: q.trim().toLowerCase() }} /></main>
      </div>
    </div>
  );
}
