import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { errMsg } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Icon } from "../components/Layout";

// Giao diện đăng nhập theo thiết kế ở mục 3.3
export default function Login() {
  const { user, login } = useAuth();
  const nav = useNavigate();
  const [ten, setTen] = useState("");
  const [mk, setMk] = useState("");
  const [err, setErr] = useState("");
  if (user) return <Navigate to="/" replace />;

  const submit = async () => {
    try { setErr(""); await login(ten, mk); nav("/"); } catch (e) { setErr(errMsg(e)); }
  };
  return (
    <div className="login-bg">
      <div className="card login">
        <div className="brandi"><Icon n="mon" size={22} /></div>
        <h1>MỘC VIỆT</h1>
        <p style={{ margin: "0 0 18px" }}>Đăng nhập hệ thống</p>
        <input placeholder="Tên đăng nhập" value={ten} onChange={(e) => setTen(e.target.value)} />
        <div style={{ height: 10 }} />
        <input type="password" placeholder="Mật khẩu" value={mk} onChange={(e) => setMk(e.target.value)} onKeyDown={(e) => e.key === "Enter" && submit()} />
        {err && <p className="err">{err}</p>}
        <button className="wide" style={{ marginTop: 18 }} onClick={submit}>Đăng nhập</button>
        <p style={{ fontSize: 12, color: "#6b746e" }}>Demo: quanly / phucvu / bep / thungan – mật khẩu 123456</p>
      </div>
    </div>
  );
}
