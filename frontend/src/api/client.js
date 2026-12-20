import axios from "axios";
import { mockGet, mockLogin } from "./mock";

// Mọi lời gọi API đi qua đây: tự gắn token, tự đăng xuất khi hết hạn (401).
// Nếu backend trả 501 (chưa cài) hoặc chưa bật, các GET được thay bằng dữ liệu mẫu (api/mock.js)
// và giao diện hiện dải thông báo "đang dùng dữ liệu mẫu".
const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem("token");
  if (token && token !== "mock") cfg.headers.Authorization = `Bearer ${token}`;
  return cfg;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    const cfg = err.config, st = err.response?.status;
    const offline = !err.response;
    if (cfg.url.includes("/auth/login") && offline) {
      const d = mockLogin(JSON.parse(cfg.data));
      if (d) { window.dispatchEvent(new Event("mock-used")); return Promise.resolve({ data: d, status: 200, config: cfg }); }
    }
    if (cfg.method === "get" && (st === 501 || offline || (localStorage.getItem("token") === "mock" && st === 401))) {
      const d = mockGet(cfg.url, cfg.params);
      if (d !== undefined) { window.dispatchEvent(new Event("mock-used")); return Promise.resolve({ data: d, status: 200, config: cfg }); }
    }
    if (st === 401 && !cfg.url.includes("/auth/login")) {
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
