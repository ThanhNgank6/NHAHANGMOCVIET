import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

/** Bọc trang cần đăng nhập. roles = danh sách vai trò được vào (Quản lý luôn được vào). */
export default function RequireRole({ roles, children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (roles && user.VaiTro !== "Quản lý" && !roles.includes(user.VaiTro))
    return <p className="error">Bạn không có quyền truy cập trang này.</p>;
  return children;
}
