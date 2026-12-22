import axios from "axios";

// Mọi lời gọi API đi qua đây: tự gắn token, tự đăng xuất khi hết hạn (401).
const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem("token");
  if (token) cfg.headers.Authorization = `Bearer ${token}`;
  return cfg;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401 && !err.config.url.includes("/auth/login")) {
      localStorage.removeItem("token"); localStorage.removeItem("user");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

/** Lấy thông báo lỗi tiếng Việt từ backend ({detail}) */
export const errMsg = (e) => {
  const d = e.response?.data?.detail;
  return typeof d === "string" ? d : d ? JSON.stringify(d) : "Không kết nối được máy chủ";
};

export default api;