import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import RequireRole from "./components/RequireRole";
import { useAuth } from "./context/AuthContext";
import Login from "./pages/Login";
import SoDoBan from "./pages/SoDoBan";
import DatBan from "./pages/DatBan";
import DonHang from "./pages/DonHang";
import ThucDon from "./pages/ThucDon";
import ThanhToan from "./pages/ThanhToan";
import BaoCao from "./pages/BaoCao";
import NhanVien from "./pages/NhanVien";

const guard = (roles, el) => <RequireRole roles={roles}>{el}</RequireRole>;
const Home = () => <Navigate to={useAuth().user?.VaiTro === "Bếp" ? "/thuc-don" : "/ban"} replace />;

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<RequireRole><Layout /></RequireRole>}>
        <Route index element={<Home />} />
        <Route path="/ban" element={guard(["Phục vụ", "Thu ngân"], <SoDoBan />)} />
        <Route path="/dat-ban" element={guard(["Phục vụ"], <DatBan />)} />
        <Route path="/don-hang" element={guard(["Phục vụ", "Thu ngân"], <DonHang />)} />
        <Route path="/thuc-don" element={guard(["Phục vụ", "Bếp"], <ThucDon />)} />
        <Route path="/bep" element={<Navigate to="/thuc-don" replace />} />
        <Route path="/thanh-toan/:maDH" element={guard(["Thu ngân"], <ThanhToan />)} />
        <Route path="/bao-cao" element={guard([], <BaoCao />)} />
        <Route path="/nhan-vien" element={guard([], <NhanVien />)} />
      </Route>
    </Routes>
  );
}
