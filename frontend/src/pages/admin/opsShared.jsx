import { useEffect, useState } from "react";
import AdminDialog from "../../components/AdminDialog";
import { api } from "../../services/api";

export const card = "min-w-0 break-words rounded-2xl border border-line bg-card p-4 sm:p-5";
export const button = "min-h-11 rounded-lg border border-line px-3 py-2 text-sm font-semibold hover:bg-modal disabled:opacity-60";
export const primary = "min-h-11 rounded-lg bg-sky-400 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-sky-300 disabled:opacity-60";
const field = "mt-1.5 block min-h-11 w-full rounded-lg border border-line bg-modal px-3 py-2 text-base";

export function useAdminList(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(false);
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    api.get(path, { signal: controller.signal })
      .then(({ data }) => { if (!controller.signal.aborted) setData(data); })
      .catch(() => { if (!controller.signal.aborted) setError(true); });
    return () => controller.abort();
  }, [path, revision]);

  return {
    data,
    error,
    reload() {
      setError(false);
      setRevision((value) => value + 1);
    },
  };
}

export function ListStatus({ resource, label }) {
  if (resource.error) return (
    <div className={card}>
      <p className="mb-2 text-red-300" role="alert">Không thể tải {label}.</p>
      <button type="button" className={button} onClick={resource.reload}>Thử lại</button>
    </div>
  );
  if (resource.data === null) return <p role="status" className="text-muted">Đang tải {label}…</p>;
  if (!resource.data.length) return <p className={card}>Chưa có {label}.</p>;
  return null;
}

export function Field({ label, options, multiline, ...props }) {
  return (
    <label className="block text-sm">
      {label}
      {options ? (
        <select className={field} {...props}>
          {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
        </select>
      ) : multiline ? <textarea className={field} rows={4} {...props} /> : <input className={field} {...props} />}
    </label>
  );
}

export function ActionDialog({ title, action = "Lưu thay đổi", onClose, onSubmit, onSaved, children }) {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    if (pending) return;
    const input = new FormData(event.currentTarget);
    setError("");
    setPending(true);
    let message;
    try {
      message = await onSubmit(input);
    } catch {
      message = "Không thể lưu thay đổi. Hãy thử lại.";
    } finally {
      setPending(false);
    }
    if (message) setError(message);
    else onSaved();
  }

  return (
    <AdminDialog title={title} onClose={() => { if (!pending) onClose(); }}>
      <form className="space-y-4" onSubmit={submit}>
        <fieldset className="min-w-0 space-y-3" disabled={pending}>{children}</fieldset>
        {error && <p role="alert" className="text-sm text-red-300">{error}</p>}
        <button type="submit" className={primary} disabled={pending}>{pending ? "Đang xử lý…" : action}</button>
      </form>
    </AdminDialog>
  );
}

export function driverOptions(drivers) {
  return drivers.map((driver) => [String(driver.id), driver.full_name]);
}
