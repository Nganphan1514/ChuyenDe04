import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { api } from "../../services/api";
import { card, DriverPage, field, formatTime, primaryButton } from "./driverShared";

const statuses = { OPEN: "Đã gửi", IN_PROGRESS: "Đang xử lý", RESOLVED: "Đã xử lý" };

export default function DriverIncidentsPage() {
  const incidents = useResource("/incidents");
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    if (submitting) return;
    const form = event.currentTarget;
    const input = new FormData(form);
    const title = input.get("title").trim();
    const description = input.get("description").trim();
    setMessage("");
    setError("");
    if (title.length < 3 || description.length < 5) {
      setError("Tiêu đề cần ít nhất 3 ký tự và mô tả cần ít nhất 5 ký tự.");
      return;
    }
    setSubmitting(true);
    try {
      await api.post("/incidents", { title, description });
      incidents.reload();
      form.reset();
      setMessage("Đã gửi báo cáo sự cố.");
    } catch {
      setError("Không thể gửi báo cáo. Hãy kiểm tra kết nối rồi thử lại.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <DriverPage title="Sự cố">
      <form className={`${card} space-y-4`} onSubmit={submit}>
        <h2 className="text-lg font-semibold">Báo cáo sự cố</h2>
        <label className="block text-sm">
          Tiêu đề
          <input className={field} name="title" minLength={3} maxLength={160} required disabled={submitting} />
        </label>
        <label className="block text-sm">
          Mô tả
          <textarea className={field} name="description" rows={4} minLength={5} maxLength={2000} required disabled={submitting} />
        </label>
        {error && <p className="text-sm text-red-300" role="alert">{error}</p>}
        {message && <p className="text-sm text-emerald-300" role="status">{message}</p>}
        <button className={primaryButton} type="submit" disabled={submitting}>
          {submitting ? "Đang gửi…" : "Gửi báo cáo"}
        </button>
      </form>
      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Báo cáo đã gửi</h2>
        <ResourceStatus resource={incidents} label="báo cáo sự cố" />
        {incidents.data?.length === 0 && <p className={card}>Bạn chưa gửi báo cáo nào.</p>}
        <ul className="grid gap-3">
          {incidents.data?.map((incident) => (
            <li key={incident.id} className={`${card} space-y-2`}>
              <h3 className="font-semibold">{incident.title}</h3>
              <p className="text-sm text-muted">{statuses[incident.status] || incident.status} · {formatTime(incident.created_at)}</p>
              <p className="whitespace-pre-wrap text-sm">{incident.description}</p>
              {incident.admin_response && (
                <div className="border-t border-line pt-2 text-sm">
                  <p className="font-semibold">Phản hồi của quản lý</p>
                  <p className="whitespace-pre-wrap">{incident.admin_response}</p>
                </div>
              )}
            </li>
          ))}
        </ul>
      </section>
    </DriverPage>
  );
}
