// Hình 18 – Giao diện báo cáo (UC10). API: GET /bao-cao/doanh-thu?tu&den&theo=ngay|thang|ca
// "Món bán chạy" và "Khách" tính ở giao diện từ /don-hang và /dat-ban cho tới khi backend có API riêng.
import { useState } from "react";
import { Err, Stat, Tabs, isoNgay, tongDon, useApi, vnd } from "../components/ui";

export default function BaoCao() {
  const [k, setK] = useState("Hôm nay");
  const h = new Date();
  const tu = k === "Hôm nay" ? h : k === "7 ngày" ? new Date(h.getFullYear(), h.getMonth(), h.getDate() - 6) : new Date(h.getFullYear(), h.getMonth(), 1);
  const [t1, t2] = [isoNgay(tu), isoNgay(h)];
  const rows = useApi(`/bao-cao/doanh-thu?tu=${t1}&den=${t2}&theo=${k === "Hôm nay" ? "ca" : "ngay"}`);
  const dh = useApi("/don-hang");
  const mon = useApi("/mon-an");
  const dat = useApi("/dat-ban");

  const trongKy = (s) => { const x = isoNgay(new Date(s)); return x >= t1 && x <= t2; };
  const tong = rows.data.reduce((s, r) => s + r.TongDoanhThu, 0);
  const tienMat = rows.data.reduce((s, r) => s + r.TienMat, 0);
  const ck = rows.data.reduce((s, r) => s + r.ChuyenKhoan, 0);
  const soDon = rows.data.reduce((s, r) => s + r.SoHoaDon, 0);
  const khach = dat.data.filter((d) => d.TrangThai === "Đã nhận bàn" && trongKy(d.NgayGioDen)).reduce((s, d) => s + d.SoKhach, 0);
  const max = Math.max(1, ...rows.data.map((r) => r.TongDoanhThu));

  const ban = {};
  dh.data.filter((d) => d.TrangThai === "Đã thanh toán" && trongKy(d.NgayGio)).forEach((d) => d.chi_tiet.forEach((c) => {
    ban[c.MaMon] = ban[c.MaMon] || { sl: 0, dt: 0 }; ban[c.MaMon].sl += c.SoLuong; ban[c.MaMon].dt += c.SoLuong * c.DonGia;
  }));
  const ten = Object.fromEntries(mon.data.map((m) => [m.MaMon, m.TenMon]));
  const top = Object.entries(ban).sort((a, b) => b[1].dt - a[1].dt).slice(0, 5);

  const xuat = () => {
    const csv = "\uFEFFNhãn,Số hóa đơn,Tiền mặt,Chuyển khoản,Tổng doanh thu\n" + rows.data.map((r) => [r.Nhan, r.SoHoaDon, r.TienMat, r.ChuyenKhoan, r.TongDoanhThu].join(",")).join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    a.download = `bao-cao-doanh-thu_${t1}_${t2}.csv`; a.click();
  };

  return (
    <div>
      <div className="bar"><Tabs items={["Hôm nay", "7 ngày", "Tháng này"]} value={k} onChange={setK} /><button className="push" onClick={xuat}>Xuất báo cáo</button></div>
      <div className="stats">
        <Stat label="Doanh thu" value={vnd(tong)} /><Stat label="Đơn hoàn tất" value={soDon} />
        <Stat label="Khách" value={khach} /><Stat label="Đơn trung bình" value={vnd(soDon ? Math.round(tong / soDon) : 0)} />
      </div>
      <Err msg={rows.err} />
      <div className="split">
        <div>
          <div className="card" style={{ marginBottom: 12 }}>
            <h3 style={{ fontSize: 13 }}>Doanh thu theo {k === "Hôm nay" ? "ca" : "ngày"}</h3>
            <div className="chart" style={{ marginBottom: 22 }}>
              {rows.data.map((r) => <div key={r.Nhan} title={vnd(r.TongDoanhThu)} style={{ height: `${(r.TongDoanhThu / max) * 100}%` }}><span>{r.Nhan}</span></div>)}
            </div>
          </div>
          <div className="card tbl">
            <table>
              <thead><tr><th>Món bán chạy</th><th>Số lượng</th><th>Doanh thu</th></tr></thead>
              <tbody>
                {top.map(([id, v]) => <tr key={id}><td>{ten[id] || "Món #" + id}</td><td>{v.sl}</td><td>{vnd(v.dt)}</td></tr>)}
                {!top.length && <tr><td colSpan="3">Chưa có dữ liệu trong kỳ.</td></tr>}
              </tbody>
            </table>
          </div>
        </div>
        <div className="card detail">
          <h3>Phương thức thanh toán</h3>
          <p>Tiền mặt</p><p><b>{vnd(tienMat)}</b></p>
          <p style={{ marginTop: 14 }}>Chuyển khoản</p><p><b>{vnd(ck)}</b></p>
          <p style={{ marginTop: 14 }}>Tổng: <b>{vnd(tienMat + ck)}</b></p>
        </div>
      </div>
    </div>
  );
}
