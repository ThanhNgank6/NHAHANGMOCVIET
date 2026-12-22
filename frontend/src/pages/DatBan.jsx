// Hình 17 – Giao diện đặt bàn (UC01).
// API: GET/POST /dat-ban, PUT /{id},
// PATCH /{id}/xac-nhan|nhan-ban|huy|khong-den

import { useState } from "react";
import { useOutletContext } from "react-router-dom";
import api from "../api/client";
import {
  Err,
  Field,
  Modal,
  Stat,
  Status,
  Tabs,
  chay,
  gio,
  ngay,
  useApi
} from "../components/ui";

// Chuyển ngày giờ sang định dạng datetime-local
const local = (s) => {
  const d = s
    ? new Date(s)
    : new Date(Date.now() + 3600e3);

  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());

  return d.toISOString().slice(0, 16);
};

// Form tạo mới và chỉnh sửa đặt bàn
function DatForm({ dat, bans, onClose, onDone }) {
  const [f, setF] = useState({
    HoTen: dat?.HoTen || "",
    SDT: dat?.SDT || "",
    MaBan: dat?.MaBan || "",
    NgayGioDen: local(dat?.NgayGioDen),
    SoKhach: dat?.SoKhach || 2,
    YeuCau: dat?.YeuCau || ""
  });

  const [err, setErr] = useState("");

  const set = (k) => (e) => {
    setF({ ...f, [k]: e.target.value });
    setErr("");
  };

  // Kiểm tra dữ liệu và lưu đặt bàn
  const luu = () => {
    setErr("");

    // Kiểm tra họ tên
    if (!f.HoTen.trim()) {
      return setErr("Vui lòng nhập họ tên khách hàng");
    }

    // RB2 – Kiểm tra số điện thoại
    if (!/^0[0-9]{9}$/.test(f.SDT.trim())) {
      return setErr(
        "Số điện thoại phải gồm 10 số và bắt đầu bằng 0"
      );
    }

    // Kiểm tra ngày giờ đến
    if (!f.NgayGioDen) {
      return setErr("Vui lòng chọn ngày giờ đến");
    }

    const thoiGian = new Date(f.NgayGioDen);

    if (Number.isNaN(thoiGian.getTime())) {
      return setErr("Ngày giờ đến không hợp lệ");
    }

    // RB16 – Không đặt bàn trong quá khứ
    const giuNguyenGio =
      dat && f.NgayGioDen === local(dat.NgayGioDen);

    if (!giuNguyenGio && thoiGian < new Date()) {
      return setErr(
        "Giờ đến không được nằm trong quá khứ"
      );
    }

    // Kiểm tra bàn
    if (!f.MaBan) {
      return setErr("Vui lòng chọn bàn");
    }

    // Kiểm tra số khách
    const soKhach = Number(f.SoKhach);

    if (!Number.isInteger(soKhach) || soKhach < 1) {
      return setErr(
        "Số khách phải là số nguyên lớn hơn 0"
      );
    }

    // Tìm thông tin bàn được chọn
    const banChon = bans.find(
      (b) => Number(b.MaBan) === Number(f.MaBan)
    );

    if (!banChon) {
      return setErr("Bàn không tồn tại");
    }

    // RB5 – Kiểm tra sức chứa của bàn
    if (soKhach > banChon.SucChua) {
      return setErr(
        `Bàn này chỉ có tối đa ${banChon.SucChua} chỗ`
      );
    }

    // Chuẩn bị dữ liệu gửi về backend
    const body = {
      ...f,
      HoTen: f.HoTen.trim(),
      SDT: f.SDT.trim(),
      MaBan: Number(f.MaBan),
      SoKhach: soKhach,
      NgayGioDen: giuNguyenGio
        ? dat.NgayGioDen
        : f.NgayGioDen,
      YeuCau: f.YeuCau.trim() || null
    };

    // Gọi API tạo mới hoặc chỉnh sửa
    chay(
      () =>
        dat
          ? api.put(`/dat-ban/${dat.MaDB}`, body)
          : api.post("/dat-ban", body),
      setErr,
      onDone
    );
  };

  return (
    <Modal
      title={dat ? "Chỉnh sửa đặt bàn" : "Tạo đặt bàn"}
      onClose={onClose}
    >
      <Field label="Họ tên khách">
        <input
          value={f.HoTen}
          onChange={set("HoTen")}
        />
      </Field>

      <Field label="Số điện thoại (10 số, bắt đầu bằng 0)">
        <input
          type="tel"
          value={f.SDT}
          onChange={set("SDT")}
        />
      </Field>

      <Field label="Ngày giờ đến">
        <input
          type="datetime-local"
          value={f.NgayGioDen}
          onChange={set("NgayGioDen")}
        />
      </Field>

      <Field label="Số khách">
        <input
          type="number"
          min="1"
          step="1"
          value={f.SoKhach}
          onChange={set("SoKhach")}
        />
      </Field>

      <Field label="Bàn">
        <select
          value={f.MaBan}
          onChange={set("MaBan")}
        >
          <option value="">-- Chọn bàn --</option>

          {bans.map((b) => (
            <option key={b.MaBan} value={b.MaBan}>
              {b.TenBan} · {b.SucChua} chỗ · {b.ViTri}
            </option>
          ))}
        </select>
      </Field>

      <Field label="Yêu cầu">
        <input
          value={f.YeuCau}
          onChange={set("YeuCau")}
        />
      </Field>

      <Err msg={err} />

      <div
        className="bar"
        style={{
          marginTop: 12,
          justifyContent: "flex-end"
        }}
      >
        <button className="out" onClick={onClose}>
          Hủy
        </button>

        <button onClick={luu}>
          Lưu
        </button>
      </div>
    </Modal>
  );
}

// Trang quản lý đặt bàn
export default function DatBan() {
  const { q } = useOutletContext();

  const dat = useApi("/dat-ban");
  const bans = useApi("/ban");

  const [loc, setLoc] = useState("Tất cả");
  const [selId, setSelId] = useState(null);
  const [form, setForm] = useState(null);
  const [err, setErr] = useState("");

  // Danh sách tên bàn
  const tenBan = Object.fromEntries(
    bans.data.map((b) => [b.MaBan, b.TenBan])
  );

  // Lấy tên bàn
  const ban = (d) =>
    d.TenBan ||
    tenBan[d.MaBan] ||
    "Bàn " + d.MaBan;

  // Thống kê theo trạng thái
  const dem = (tt) =>
    dat.data.filter((d) => d.TrangThai === tt).length;

  // Lọc và tìm kiếm đặt bàn
  const ds = dat.data.filter(
    (d) =>
      (loc === "Tất cả" || d.TrangThai === loc) &&
      (
        (d.HoTen || "") +
        (d.SDT || "") +
        ban(d)
      )
        .toLowerCase()
        .includes((q || "").toLowerCase())
  );

  // Lượt đặt bàn đang được chọn
  const cur = dat.data.find(
    (d) => d.MaDB === selId
  );

  // Thay đổi trạng thái đặt bàn
  const doi = (hanhDong, body) => {
    if (!cur) return;

    setErr("");

    chay(
      () =>
        api.patch(
          `/dat-ban/${cur.MaDB}/${hanhDong}`,
          body
        ),
      setErr,
      dat.reload
    );
  };

  // Hủy đặt bàn
  const huyDatBan = () => {
    const lyDo = window.prompt(
      "Lý do hủy (có thể bỏ trống):"
    );

    // Người dùng bấm Cancel thì không thực hiện hủy
    if (lyDo === null) return;

    doi("huy", {
      LyDo: lyDo.trim() || null
    });
  };

  return (
    <div>
      {/* Thống kê đặt bàn */}
      <div className="stats">
        <Stat
          label="Lượt đặt"
          value={dat.data.length}
        />

        <Stat
          label="Chờ xác nhận"
          value={dem("Chờ xác nhận")}
        />

        <Stat
          label="Đã xác nhận"
          value={dem("Đã xác nhận")}
        />

        <Stat
          label="Không đến"
          value={dem("Không đến")}
        />
      </div>

      {/* Bộ lọc và nút tạo đặt bàn */}
      <div className="bar">
        <Tabs
          items={[
            "Tất cả",
            "Chờ xác nhận",
            "Đã xác nhận"
          ]}
          value={loc}
          onChange={setLoc}
        />

        <button
          className="push"
          onClick={() => {
            setErr("");
            setForm("moi");
          }}
        >
          + Tạo đặt bàn
        </button>
      </div>

      <Err msg={dat.err || bans.err || err} />

      <div className="split">
        {/* Danh sách đặt bàn */}
        <div className="card tbl">
          <table>
            <thead>
              <tr>
                <th>Khách hàng</th>
                <th>Ngày giờ đến</th>
                <th>Số khách</th>
                <th>Bàn</th>
                <th>Trạng thái</th>
              </tr>
            </thead>

            <tbody>
              {ds.map((d) => (
                <tr
                  key={d.MaDB}
                  className={`row ${
                    d.MaDB === selId ? "sel" : ""
                  }`}
                  onClick={() => {
                    setSelId(d.MaDB);
                    setErr("");
                  }}
                >
                  <td>
                    {d.HoTen || "Khách #" + d.MaKH}
                  </td>

                  <td>
                    <div style={{ fontWeight: 600 }}>
                      {gio(d.NgayGioDen)}
                    </div>

                    <div
                      style={{
                        fontSize: "13px",
                        color: "#64748b",
                        marginTop: "4px"
                      }}
                    >
                      {ngay(d.NgayGioDen)}
                    </div>
                  </td>

                  <td>{d.SoKhach}</td>

                  <td>{ban(d)}</td>

                  <td>
                    <Status s={d.TrangThai} />
                  </td>
                </tr>
              ))}

              {!ds.length && (
                <tr>
                  <td colSpan="5">
                    Chưa có lượt đặt bàn.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Chi tiết đặt bàn */}
        <div className="card detail">
          <h3>Chi tiết đặt bàn</h3>

          {!cur && (
            <p>Chọn một lượt đặt để xem chi tiết.</p>
          )}

          {cur && (
            <>
              <p>
                <b>
                  {cur.HoTen || "Khách #" + cur.MaKH}
                </b>
              </p>

              {cur.SDT && (
                <p>SĐT: {cur.SDT}</p>
              )}

              <p>
                Giờ đến: {gio(cur.NgayGioDen)},{" "}
                {ngay(cur.NgayGioDen)}
              </p>

              <p>Số khách: {cur.SoKhach}</p>

              <p>Bàn: {ban(cur)}</p>

              {cur.YeuCau && (
                <p>Yêu cầu: {cur.YeuCau}</p>
              )}

              {cur.LyDoHuy && (
                <p>Lý do hủy: {cur.LyDoHuy}</p>
              )}

              <p>
                Trạng thái:{" "}
                <Status s={cur.TrangThai} />
              </p>

              {/* Xác nhận đặt bàn */}
              {cur.TrangThai === "Chờ xác nhận" && (
                <button
                  className="wide"
                  onClick={() => doi("xac-nhan")}
                >
                  Xác nhận
                </button>
              )}

              {/* Nhận bàn */}
              {cur.TrangThai === "Đã xác nhận" && (
                <button
                  className="wide"
                  onClick={() => doi("nhan-ban")}
                >
                  Nhận bàn
                </button>
              )}

              {/* Báo khách không đến */}
              {cur.TrangThai === "Đã xác nhận" && (
                <button
                  className="out wide"
                  onClick={() => doi("khong-den")}
                >
                  Báo không đến
                </button>
              )}

              {/* Chỉnh sửa và hủy đặt bàn */}
              {[
                "Chờ xác nhận",
                "Đã xác nhận"
              ].includes(cur.TrangThai) && (
                <>
                  <button
                    className="out wide"
                    onClick={() => {
                      setErr("");
                      setForm(cur);
                    }}
                  >
                    Chỉnh sửa
                  </button>

                  <button
                    className="danger wide"
                    onClick={huyDatBan}
                  >
                    Hủy đặt bàn
                  </button>
                </>
              )}
            </>
          )}
        </div>
      </div>

      {/* Hiển thị form tạo mới hoặc chỉnh sửa */}
      {form && (
        <DatForm
          dat={form === "moi" ? null : form}
          bans={bans.data}
          onClose={() => setForm(null)}
          onDone={() => {
            setForm(null);
            setErr("");
            dat.reload();
          }}
        />
      )}
    </div>
  );
}