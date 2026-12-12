import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { api } from "../../services/api";
import { formatTime } from "../../services/fleetTime";
import { ActionDialog, button, card, Field, ListStatus } from "./opsShared";

const statuses = { OPEN: "Mới báo cáo", IN_PROGRESS: "Đang xử lý", RESOLVED: "Đã xử lý" };

export default function IncidentsPage() {
  const incidents = useResource("/incidents");
  const [responding, setResponding] = useState(null);
  const [notice, setNotice] = useState("");

  async function respond(input) {
    const response = input.get("admin_response").trim();
    if (response.length < 2) return "Phản hồi cần ít nhất 2 ký tự.";
    await api.patch(`/incidents/${responding.id}`, {
      status: input.get("status"),
      admin_response: response,
    });
  }

  return (
    <section className="space-y-4">
      <h1 className="text-2xl font-bold">Quản lý sự cố</h1>
      {notice && <p className="text-emerald-300" role="status">{notice}</p>}
      <ListStatus resource={incidents} label="báo cáo sự cố" />
      <ul className="grid gap-3 xl:grid-cols-2">
        {incidents.data?.map((incident) => (
          <li key={incident.id} className={`${card} space-y-2`}>
            <h2 className="font-semibold">{incident.title}</h2>
            <p className="text-sm text-muted">
              {incident.driver_name || "Tài xế không rõ"} · {formatTime(incident.created_at)}{incident.license_plate && ` · ${incident.license_plate}`}
            </p>
            <p className="text-sm text-sky-300">{statuses[incident.status] || incident.status}</p>
            <p className="whitespace-pre-wrap text-sm">{incident.description}</p>
            {incident.admin_response && <div className="border-t border-line pt-2 text-sm">
              <p className="font-semibold">Phản hồi của quản lý</p>
              <p className="whitespace-pre-wrap">{incident.admin_response}</p>
            </div>}
            <button type="button" className={button} onClick={() => setResponding(incident)}>Phản hồi sự cố</button>
          </li>
        ))}
      </ul>
      {responding && <ActionDialog title="Phản hồi sự cố" onClose={() => setResponding(null)} onSubmit={respond} onSaved={() => {
        setResponding(null);
        incidents.reload();
        setNotice("Đã lưu phản hồi sự cố.");
      }}>
        <Field label="Trạng thái" name="status" options={[["IN_PROGRESS", statuses.IN_PROGRESS], ["RESOLVED", statuses.RESOLVED]]}
          defaultValue={responding.status === "OPEN" ? "IN_PROGRESS" : responding.status} />
        <Field label="Phản hồi của quản lý" name="admin_response" multiline defaultValue={responding.admin_response || ""} required minLength={2} maxLength={2000} />
      </ActionDialog>}
    </section>
  );
}
