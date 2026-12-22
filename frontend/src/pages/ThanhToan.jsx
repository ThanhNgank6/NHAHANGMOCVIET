// Hình 21 (tiền mặt) + Hình 22 (chuyển khoản) – UC07 lập hóa đơn + UC06 thanh toán
// API: GET /don-hang/{id}, GET /hoa-don, POST /hoa-don/don-hang/{id}, POST /thanh-toan, PATCH /thanh-toan/{id}/xac-nhan
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api, { errMsg } from "../api/client";
import { Err, Tabs, chay, maDH, tongDon, useApi, vnd } from "../components/ui";

const VAT_XEM_TRUOC = 0.08; // chỉ dùng để xem trước khi chưa có hóa đơn; số thật lấy từ hóa đơn (config.VAT_RATE)

export default function ThanhToan() {
  const { maDH: id } = useParams();
  const nav = useNavigate();
  const don = useApi(`/don-hang/${id}`);
  const mon = useApi("/mon-an");
  const [hd, setHd] = useState(null);
  const [pt, setPt] = useState("Tiền mặt");
  const [khachDua, setKhachDua] = useState("");
  const [daKiemTra, setDaKiemTra] = useState(false);
  const [err, setErr] = useState("");
  const [xong, setXong] = useState(false);

  // UC07: mở trang chỉ TÌM hóa đơn; bấm nút mới lập (RB13)
  useEffect(() => {
    api.get("/hoa-don")
      .then((r) => setHd(r.data.find((h) => h.MaDH === Number(id)) || null))
      .catch((e) => setErr(errMsg(e)));
  }, [id]);

  const lapHoaDon = () => chay(async () => setHd((await api.post(`/hoa-don/don-hang/${id}`)).data), setErr);

  const d = don.raw;
  const tamTinh = hd?.TamTinh ?? tongDon(d);
  const vat = hd?.ThueVAT ?? Math.round(tamTinh * VAT_XEM_TRUOC);
  const tong = hd?.TongTien ?? tamTinh + vat;
  const dua = Number(khachDua) || 0;
  const ten = Object.fromEntries(mon.data.map((m) => [m.MaMon, m.TenMon]));

  const xacNhan = () => {
    if (!hd) return setErr("Chưa có hóa đơn để thanh toán");
    if (pt === "Tiền mặt" && dua < tong) return setErr("Tiền khách đưa chưa đủ (RB15)");
    if (pt === "Chuyển khoản" && !daKiemTra) return setErr("Hãy kiểm tra giao dịch báo có trước khi xác nhận (RB15)");
    chay(async () => {
      const tt = (await api.post("/thanh-toan", { MaHD: hd.MaHD, PhuongThuc: pt, SoTien: tong, TienKhachDua: pt === "Tiền mặt" ? dua : null })).data;
      if (pt === "Chuyển khoản") await api.patch(`/thanh-toan/${tt.MaTT}/xac-nhan`);
      setXong(true);
    }, setErr);
  };

  if (xong) return (
    <div className="card" style={{ maxWidth: 420 }}>
      <h2>Đã thanh toán</h2><p>Đơn {maDH(id)} · {pt} · {vnd(tong)}</p>
      <button onClick={() => nav("/ban")}>Về sơ đồ bàn</button>
    </div>
  );

  return (
    <div>
      <h2 style={{ fontSize: 16, marginBottom: 12 }}>Thanh toán {pt.toLowerCase()} · đơn {maDH(id)}</h2>
      <Err msg={don.err || err} />
      <div className="split" style={{ gridTemplateColumns: "minmax(0,1fr) 340px" }}>
        <div>
          <div className="card tbl" style={{ marginBottom: 12 }}>
            <table>
              <thead><tr><th>Món</th><th>SL</th><th>Đơn giá</th><th>Thành tiền</th></tr></thead>
              <tbody>{(d?.chi_tiet || []).map((c) => (
                <tr key={c.MaCTDH}><td>{ten[c.MaMon] || "Món #" + c.MaMon}</td><td>{c.SoLuong}</td><td>{vnd(c.DonGia)}</td><td>{vnd(c.SoLuong * c.DonGia)}</td></tr>
              ))}</tbody>
            </table>
          </div>
          <div className="stats" style={{ gridTemplateColumns: "repeat(3,1fr)" }}>
            <div className="card stat"><span>Tạm tính</span><b>{vnd(tamTinh)}</b></div>
            <div className="card stat"><span>Thuế VAT</span><b>{vnd(vat)}</b></div>
            <div className="card stat"><span>Tổng thanh toán</span><b>{vnd(tong)}</b></div>
          </div>
        </div>
        <div className="card">
          <div className="bar"><Tabs items={["Tiền mặt", "Chuyển khoản"]} value={pt} onChange={(v) => { setPt(v); setErr(""); }} /></div>
          {pt === "Tiền mặt" ? (
            <>
              <input type="number" min="0" placeholder="Tiền khách đưa" value={khachDua} onChange={(e) => setKhachDua(e.target.value)} />
              <div className="card" style={{ marginTop: 12 }}>
                <span style={{ fontSize: 12, color: "var(--mu)" }}>Tiền thừa trả khách</span>
                <div className="big">{vnd(Math.max(0, dua - tong))}</div>
              </div>
            </>
          ) : (
            <>
              <div className="qr"><span>Mã QR</span><b style={{ color: "var(--tx)", fontSize: 13 }}>{vnd(tong)} · Nội dung: {maDH(id)}</b></div>
              <label style={{ display: "flex", gap: 8, alignItems: "center", margin: 0, color: "var(--tx)", fontSize: 13 }}>
                <input type="checkbox" style={{ width: "auto" }} checked={daKiemTra} onChange={(e) => setDaKiemTra(e.target.checked)} />Đã kiểm tra giao dịch báo có
              </label>
            </>
          )}
          {hd?.TrangThai === "Đã thanh toán" ? <p>Hóa đơn này đã thanh toán.</p>
            : hd ? <button className="wide" style={{ marginTop: 24 }} onClick={xacNhan}>Xác nhận đã nhận tiền</button>
            : <button className="wide" style={{ marginTop: 24 }} onClick={lapHoaDon}>Lập hóa đơn</button>}
          <button className="out wide" onClick={() => nav(-1)}>Quay lại</button>
        </div>
      </div>
    </div>
  );
}