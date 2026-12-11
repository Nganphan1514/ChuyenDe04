import { useEffect, useState } from "react";
import { QrCode } from "lucide-react";
import AdminDialog from "../../components/AdminDialog";
import QrCccdScannerModal from "../../components/QrCccdScannerModal";
import { api } from "../../services/api";

const card = "rounded-2xl border border-line bg-card p-4 sm:p-5";
const button = "inline-flex min-h-11 items-center justify-center gap-2 rounded-lg border border-line px-3 py-2 text-sm font-semibold hover:bg-modal disabled:opacity-60";
const primary = "min-h-11 rounded-lg bg-sky-400 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-sky-300 disabled:opacity-60";
const field = "mt-1.5 block min-h-11 w-full rounded-lg border border-line bg-modal px-3 py-2 text-base text-ink";

const identityFields = [
  { name: "full_name", label: "Họ tên", required: true, minLength: 2, maxLength: 120 },
  { name: "cccd_number", label: "Số CCCD", required: true, inputMode: "numeric", pattern: "[0-9]{12}", maxLength: 12 },
  { name: "date_of_birth", label: "Ngày sinh", type: "date" },
  { name: "gender", label: "Giới tính", maxLength: 16 },
  { name: "address", label: "Địa chỉ", maxLength: 255 },
  { name: "phone", label: "Số điện thoại", type: "tel", maxLength: 20 },
  { name: "license_number", label: "Số giấy phép lái xe", maxLength: 32 },
  { name: "username", label: "Tên đăng nhập", required: true, minLength: 3, maxLength: 64, autoComplete: "off" },
  { name: "password", label: "Mật khẩu ban đầu", required: true, type: "password", minLength: 6, maxLength: 72, autoComplete: "new-password" },
];

function DriverForm({ onCreated, onClose }) {
  const [values, setValues] = useState({});
  const [scannerOpen, setScannerOpen] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  function fillFromQr(parsed) {
    setValues((previous) => ({
      ...previous,
      full_name: parsed.full_name,
      cccd_number: parsed.cccd_number,
      date_of_birth: parsed.date_of_birth,
      gender: parsed.gender,
      address: parsed.address,
      username: previous.username?.trim() ? previous.username : parsed.suggested_username,
    }));
    setScannerOpen(false);
  }

  async function create(event) {
    event.preventDefault();
    if (pending) return;
    setError("");
    const payload = Object.fromEntries(identityFields
      .map(({ name }) => [name, name === "password" ? values[name] : values[name]?.trim()])
      .filter(([, value]) => value));
    if ((payload.full_name?.length || 0) < 2 || (payload.username?.length || 0) < 3) {
      setError("Họ tên cần ít nhất 2 ký tự và tên đăng nhập cần ít nhất 3 ký tự.");
      return;
    }
    if (new TextEncoder().encode(payload.password).length > 72) {
      setError("Mật khẩu quá dài. Hãy dùng tối đa 72 byte.");
      return;
    }
    setPending(true);
    try {
      await api.post("/drivers", payload);
      onCreated();
    } catch (requestError) {
      setError(requestError.response?.status === 409
        ? "Tên đăng nhập hoặc số CCCD đã được sử dụng."
        : "Không thể tạo tài khoản. Hãy kiểm tra thông tin rồi thử lại.");
    } finally {
      setPending(false);
    }
  }

  return (
    <>
      <form className={`${card} space-y-4`} onSubmit={create}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-semibold">Tạo tài khoản tài xế</h2>
          <button type="button" className={button} disabled={pending} onClick={() => setScannerOpen(true)}>
            <QrCode size={17} aria-hidden="true" /> Quét QR CCCD
          </button>
        </div>
        <fieldset className="grid min-w-0 gap-4 sm:grid-cols-2" disabled={pending}>
          {identityFields.map(({ name, label, ...attributes }) => (
            <label className="block min-w-0 text-sm" key={name}>
              {label}
              <input
                className={field} name={name} {...attributes} value={values[name] ?? ""}
                onChange={(event) => setValues({ ...values, [name]: event.target.value })}
              />
            </label>
          ))}
        </fieldset>
        {error && <p role="alert" className="text-sm text-red-300">{error}</p>}
        <div className="flex flex-wrap gap-2">
          <button type="submit" className={primary} disabled={pending}>{pending ? "Đang tạo…" : "Tạo tài khoản"}</button>
          <button type="button" className={button} disabled={pending} onClick={onClose}>Hủy</button>
        </div>
      </form>
      {scannerOpen && <QrCccdScannerModal onClose={() => setScannerOpen(false)} onParsed={fillFromQr} />}
    </>
  );
}

function NotificationDialog({ driver, onClose, onSent }) {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function send(event) {
    event.preventDefault();
    if (pending) return;
    const form = new FormData(event.currentTarget);
    const title = form.get("title").trim();
    const message = form.get("message").trim();
    if (title.length < 2 || message.length < 2) {
      setError("Tiêu đề và nội dung đều cần ít nhất 2 ký tự.");
      return;
    }
    setPending(true);
    setError("");
    try {
      await api.post("/notifications", { recipient_user_id: driver.user_id, title, message });
      onSent();
    } catch {
      setError("Không thể gửi thông báo. Hãy thử lại.");
    } finally {
      setPending(false);
    }
  }

  return (
    <AdminDialog title={`Gửi thông báo cho ${driver.full_name}`} onClose={() => { if (!pending) onClose(); }}>
      <form className="space-y-3" onSubmit={send}>
        <label className="block text-sm">
          Tiêu đề
          <input name="title" className={field} minLength={2} maxLength={160} required disabled={pending} />
        </label>
        <label className="block text-sm">
          Nội dung
          <textarea name="message" className={field} rows={4} minLength={2} maxLength={2000} required disabled={pending} />
        </label>
        {error && <p role="alert" className="text-sm text-red-300">{error}</p>}
        <button type="submit" className={primary} disabled={pending}>{pending ? "Đang gửi…" : "Gửi thông báo"}</button>
      </form>
    </AdminDialog>
  );
}

export default function DriversPage() {
  const [drivers, setDrivers] = useState(null);
  const [revision, setRevision] = useState(0);
  const [loadError, setLoadError] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [recipient, setRecipient] = useState(null);
  const [pendingId, setPendingId] = useState(null);
  const [notice, setNotice] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    api.get("/drivers", { signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setDrivers(data); })
      .catch(() => { if (!controller.signal.aborted) setLoadError(true); });
    return () => controller.abort();
  }, [revision]);

  function reload() {
    setLoadError(false);
    setRevision((value) => value + 1);
  }

  async function toggle(driver) {
    setPendingId(driver.id);
    setNotice(null);
    try {
      const { data } = await api.put(`/drivers/${driver.id}`, { is_active: !driver.is_active });
      setDrivers((items) => items.map((item) => item.id === data.id ? data : item));
      setNotice({ text: data.is_active ? "Đã mở khóa tài khoản." : "Đã khóa tài khoản." });
    } catch {
      setNotice({ error: true, text: "Không thể cập nhật trạng thái tài khoản. Hãy thử lại." });
    } finally {
      setPendingId(null);
    }
  }

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Quản lý tài xế</h1>
        {!createOpen && <button type="button" className={primary} onClick={() => setCreateOpen(true)}>Thêm tài xế</button>}
      </div>
      {notice && <p className={notice.error ? "text-red-300" : "text-emerald-300"} role={notice.error ? "alert" : "status"}>{notice.text}</p>}
      {createOpen && <DriverForm onClose={() => setCreateOpen(false)} onCreated={() => {
        setCreateOpen(false);
        setNotice({ text: "Đã tạo tài khoản tài xế." });
        reload();
      }} />}
      {loadError && (
        <div className={card}>
          <p className="mb-2 text-red-300" role="alert">Không thể tải danh sách tài xế.</p>
          <button type="button" className={button} onClick={reload}>Thử lại</button>
        </div>
      )}
      {drivers === null && !loadError && <p role="status" className="text-muted">Đang tải danh sách tài xế…</p>}
      {drivers?.length === 0 && <p className={card}>Chưa có tài xế.</p>}
      <ul className="grid gap-3 xl:grid-cols-2">
        {drivers?.map((driver) => (
          <li key={driver.id} className={`${card} min-w-0 break-words`}>
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div className="min-w-0">
                <h2 className="font-semibold">{driver.full_name}</h2>
                <p className="mt-1 text-sm text-muted">{driver.username}</p>
              </div>
              <span className={`rounded-full px-2.5 py-1 text-xs ${driver.is_active ? "bg-emerald-500/15 text-emerald-300" : "bg-slate-600/30 text-slate-300"}`}>
                {driver.is_active ? "Hoạt động" : "Đã khóa"}
              </span>
            </div>
            <p className="mt-3 text-sm text-muted">CCCD {driver.cccd_number}</p>
            <div className="mt-3 flex flex-wrap gap-2">
              <button type="button" className={button} disabled={pendingId !== null} onClick={() => toggle(driver)}>
                {pendingId === driver.id ? "Đang cập nhật…" : driver.is_active ? "Khóa tài khoản" : "Mở khóa tài khoản"}
              </button>
              <button type="button" className={button} onClick={() => setRecipient(driver)}>Gửi thông báo</button>
            </div>
          </li>
        ))}
      </ul>
      {recipient && <NotificationDialog driver={recipient} onClose={() => setRecipient(null)} onSent={() => {
        setRecipient(null);
        setNotice({ text: "Đã gửi thông báo cho tài xế." });
      }} />}
    </section>
  );
}
