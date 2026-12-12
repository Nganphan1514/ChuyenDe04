import { useState } from "react";
import DataTable from "../../components/DataTable";
import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { api } from "../../services/api";
import { formatTime } from "../../services/fleetTime";

export default function NotificationsPage() {
  const notifications = useResource("/notifications");
  const drivers = useResource("/drivers");

  const [recipientUserId, setRecipientUserId] = useState("");
  const [title, setTitle] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState(null);

  async function handleSend(event) {
    event.preventDefault();
    if (!recipientUserId) return;
    setFeedback(null);
    setSubmitting(true);
    try {
      await api.post("/notifications", {
        recipient_user_id: Number(recipientUserId),
        title: title.trim(),
        message: message.trim(),
      });
      setTitle("");
      setMessage("");
      setFeedback({ type: "ok", text: "Đã gửi thông báo tới tài xế." });
      notifications.reload();
    } catch (err) {
      setFeedback({
        type: "err",
        text: err.response?.data?.detail || "Không thể gửi thông báo.",
      });
    } finally {
      setSubmitting(false);
    }
  }

  const driverNameByUserId = new Map(
    (drivers.data || []).map((d) => [d.user_id, `${d.full_name} (${d.username})`])
  );

  return (
    <div className="space-y-6 text-slate-100">
      <div>
        <h1 className="text-2xl font-bold">Thông báo Đội xe</h1>
        <p className="text-sm text-slate-400">
          Gửi thông báo trực tiếp tới tài xế và theo dõi trạng thái đã đọc.
        </p>
      </div>

      <form onSubmit={handleSend} className="space-y-4 rounded-xl border border-line bg-card p-5">
        <h2 className="text-base font-semibold">Soạn thông báo mới</h2>
        <div className="grid gap-4 md:grid-cols-2">
          <label className="block text-sm">
            Người nhận (Tài xế)
            <select
              className="mt-1 w-full rounded-lg border border-line bg-slate-950 px-3 py-2 text-sm text-ink"
              value={recipientUserId}
              onChange={(e) => setRecipientUserId(e.target.value)}
              required
            >
              <option value="">-- Chọn tài xế --</option>
              {(drivers.data || []).map((d) => (
                <option key={d.id} value={d.user_id}>
                  {d.full_name} ({d.username})
                </option>
              ))}
            </select>
          </label>
          <label className="block text-sm">
            Tiêu đề
            <input
              className="mt-1 w-full rounded-lg border border-line bg-slate-950 px-3 py-2 text-sm text-ink"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
              minLength={2}
              maxLength={160}
              placeholder="VD: Nhắc nhở nghỉ giữa ca tuyến Đà Nẵng - Huế"
            />
          </label>
        </div>
        <label className="block text-sm">
          Nội dung thông báo
          <textarea
            className="mt-1 w-full rounded-lg border border-line bg-slate-950 px-3 py-2 text-sm text-ink"
            rows={3}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            required
            minLength={2}
            maxLength={2000}
            placeholder="Nhập nội dung cần gửi tới tài xế..."
          />
        </label>
        {feedback && (
          <p className={`text-sm ${feedback.type === "ok" ? "text-emerald-300" : "text-red-300"}`} role="status">
            {feedback.text}
          </p>
        )}
        <button
          type="submit"
          disabled={submitting}
          className="min-h-11 rounded-lg bg-cyan-500 px-4 py-2 text-xs font-bold text-slate-950 hover:bg-cyan-400"
        >
          {submitting ? "Đang gửi..." : "Gửi thông báo"}
        </button>
      </form>

      <ResourceStatus
        resource={notifications}
        label="lịch sử thông báo"
        emptyMessage="Chưa có thông báo nào được gửi."
      />
      {notifications.data?.length > 0 && (
        <div className="rounded-xl border border-line bg-card">
          <DataTable
            label="Lịch sử thông báo"
            columns={["Thời gian", "Người nhận", "Tiêu đề", "Nội dung", "Trạng thái"]}
          >
            {notifications.data.map((n) => (
              <tr key={n.id} className="hover:bg-slate-900/40">
                <td className="py-2.5 pr-3 text-xs text-slate-300">{formatTime(n.created_at)}</td>
                <td className="py-2.5 pr-3 text-xs font-medium">
                  {driverNameByUserId.get(n.recipient_user_id) || `User #${n.recipient_user_id}`}
                </td>
                <td className="py-2.5 pr-3 font-semibold">{n.title}</td>
                <td className="py-2.5 pr-3 text-xs text-slate-300">{n.message}</td>
                <td className="py-2.5 text-xs">
                  {n.is_read ? (
                    <span className="rounded bg-emerald-500/20 px-2 py-0.5 text-emerald-300">Đã đọc</span>
                  ) : (
                    <span className="rounded bg-amber-500/20 px-2 py-0.5 text-amber-200">Chưa đọc</span>
                  )}
                </td>
              </tr>
            ))}
          </DataTable>
        </div>
      )}
    </div>
  );
}
