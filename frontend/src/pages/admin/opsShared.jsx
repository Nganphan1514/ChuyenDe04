import { useState } from "react";
import Modal from "../../components/Modal";
import ResourceStatus from "../../components/ResourceStatus";

export const card = "min-w-0 break-words rounded-2xl border border-line bg-card p-4 sm:p-5";
export const button = "min-h-11 rounded-lg border border-line px-3 py-2 text-sm font-semibold hover:bg-modal disabled:opacity-60";
export const primary = "min-h-11 rounded-lg bg-sky-400 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-sky-300 disabled:opacity-60";
const field = "mt-1.5 block min-h-11 w-full rounded-lg border border-line bg-modal px-3 py-2 text-base";

export function ListStatus({ resource, label }) {
  return <ResourceStatus resource={resource} label={label} emptyMessage={`Chưa có ${label}.`} />;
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
    <Modal title={title} onClose={onClose} closeDisabled={pending}>
      <form className="space-y-4" onSubmit={submit}>
        <fieldset className="min-w-0 space-y-3" disabled={pending}>{children}</fieldset>
        {error && <p role="alert" className="text-sm text-red-300">{error}</p>}
        <button type="submit" className={primary} disabled={pending}>{pending ? "Đang xử lý…" : action}</button>
      </form>
    </Modal>
  );
}

export function driverOptions(drivers) {
  return drivers.map((driver) => [String(driver.id), driver.full_name]);
}
