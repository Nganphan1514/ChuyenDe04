import { useMemo, useState } from "react";
import AlertSnapshot from "../../components/AlertSnapshot";
import DataTable from "../../components/DataTable";
import EmptyState from "../../components/EmptyState";
import Modal from "../../components/Modal";
import ResourceStatus from "../../components/ResourceStatus";
import StatusBadge from "../../components/StatusBadge";
import { useResource } from "../../hooks/useResource";
import { api } from "../../services/api";
import { formatTime } from "../../services/fleetTime";

export default function AlertsPage() {
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const params = useMemo(() => ({ status: statusFilter || undefined }), [statusFilter]);
  const alerts = useResource("/alerts", { params });

  const handleTransition = async (alertId, targetStatus) => {
    if (pending) return;
    setError("");
    setPending(true);
    try {
      const { data: updated } = await api.patch(`/alerts/${alertId}/status`, {
        status: targetStatus,
        resolution_note: note || undefined,
      });
      alerts.setData((items) => items
        .map((item) => item.id === updated.id ? updated : item)
        .filter((item) => !statusFilter || item.status === statusFilter));
      setSelectedAlert(updated);
      setNote("");
    } catch (requestError) {
      const detail = requestError.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Không thể cập nhật trạng thái cảnh báo");
    } finally {
      setPending(false);
    }
  };

  return (
    <div className="space-y-5 text-slate-100">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Quản lý Vòng đời Cảnh báo</h1>
          <p className="text-sm text-slate-400">NEW → ACKNOWLEDGED → RESOLVED / FALSE_ALARM (ghi audit_logs)</p>
        </div>
        <div className="flex flex-wrap gap-2">
          {["", "NEW", "ACKNOWLEDGED", "RESOLVED", "FALSE_ALARM"].map((st) => (
            <button
              key={st || "ALL"}
              type="button"
              aria-pressed={statusFilter === st}
              onClick={() => setStatusFilter(st)}
              className={`min-h-11 rounded-lg px-3 py-1.5 text-xs font-semibold ${
                statusFilter === st
                  ? "bg-cyan-500 text-slate-950"
                  : "border border-slate-700 bg-[#101726] text-slate-300"
              }`}
            >
              {st || "Tất cả"}
            </button>
          ))}
        </div>
      </div>

      <ResourceStatus resource={alerts} label="danh sách cảnh báo" emptyMessage="Chưa có cảnh báo phù hợp." />
      {alerts.data?.length > 0 && (
        <div className="rounded-xl border border-line bg-card">
          <DataTable label="Danh sách cảnh báo" columns={["Thời gian", "Xe / Tài xế", "Loại", "Chỉ số", "Trạng thái", "Thao tác"]}>
            {alerts.data.map((a) => (
              <tr key={a.id} className="hover:bg-slate-900/40">
                <td className="py-2.5 pr-3 text-slate-300">
                  {formatTime(a.occurred_at)}
                </td>
                <td className="py-2.5 pr-3">
                  <div className="font-semibold">{a.license_plate || a.device_code || "—"}</div>
                  <div className="text-xs text-slate-400">{a.driver_name || "Chưa gán tài xế"}</div>
                </td>
                <td className="py-2.5 pr-3 font-bold text-red-400">{a.alert_type}</td>
                <td className="py-2.5 pr-3 font-mono text-xs text-slate-300">
                  EAR {a.ear_value ?? "—"} | PERCLOS{" "}
                  {a.perclos_value != null ? `${(a.perclos_value * 100).toFixed(0)}%` : "—"}
                </td>
                <td className="py-2.5 pr-3">
                  <StatusBadge status={a.status} />
                </td>
                <td className="py-2.5">
                  <button
                    type="button"
                    onClick={() => {
                      setError("");
                      setSelectedAlert(a);
                      setNote(a.resolution_note || "");
                    }}
                    className="min-h-11 rounded-lg bg-cyan-500/20 px-3 py-1 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/30"
                  >
                    Chi tiết / Xử lý
                  </button>
                </td>
              </tr>
            ))}
          </DataTable>
        </div>
      )}

      {selectedAlert && (
        <Modal title={"Chi tiết Cảnh báo #" + selectedAlert.id} onClose={() => setSelectedAlert(null)} closeDisabled={pending}>
          <div className="space-y-4">
            {selectedAlert.snapshot_path ? (
              <AlertSnapshot key={selectedAlert.snapshot_path} filename={selectedAlert.snapshot_path} />
            ) : (
              <EmptyState>Không có ảnh đính kèm.</EmptyState>
            )}

            <div className="grid gap-2 text-xs text-slate-300 sm:grid-cols-2">
              <div>Loại: <strong>{selectedAlert.alert_type}</strong></div>
              <div>Trạng thái: <strong>{selectedAlert.status}</strong></div>
              <div>EAR: {selectedAlert.ear_value ?? "—"} | MAR: {selectedAlert.mar_value ?? "—"}</div>
              <div>Pitch: {selectedAlert.head_pitch ?? "—"}° | Yaw: {selectedAlert.head_yaw ?? "—"}°</div>
            </div>

            <label className="block text-sm text-muted">
              Ghi chú xử lý (lưu audit_logs)
              <textarea
                disabled={pending}
                rows={2}
                value={note}
                onChange={(e) => setNote(e.target.value)}
                placeholder="Ví dụ: Đã gọi nhắc tài xế tấp vào trạm dừng nghỉ..."
                className="mt-1 block w-full rounded-lg border border-line bg-modal p-2 text-base text-ink"
              />
            </label>
            {error && <p role="alert" className="text-sm text-red-300">{error}</p>}

            <div className="flex flex-wrap justify-end gap-2">
              {selectedAlert.status === "NEW" && (
                <button
                  type="button"
                  disabled={pending}
                  onClick={() => handleTransition(selectedAlert.id, "ACKNOWLEDGED")}
                  className="min-h-11 rounded-lg disabled:opacity-60 bg-amber-500 px-3.5 py-2 text-xs font-bold text-slate-950"
                >
                  Xác nhận (ACK)
                </button>
              )}
              {(selectedAlert.status === "NEW" || selectedAlert.status === "ACKNOWLEDGED") && (
                <>
                  <button
                    type="button"
                    disabled={pending}
                    onClick={() => handleTransition(selectedAlert.id, "RESOLVED")}
                    className="min-h-11 rounded-lg disabled:opacity-60 bg-emerald-500 px-3.5 py-2 text-xs font-bold text-slate-950"
                  >
                    Đã xử lý (RESOLVED)
                  </button>
                  <button
                    type="button"
                    disabled={pending}
                    onClick={() => handleTransition(selectedAlert.id, "FALSE_ALARM")}
                    className="min-h-11 rounded-lg disabled:opacity-60 border border-slate-600 px-3.5 py-2 text-xs font-semibold text-slate-200"
                  >
                    Báo giả (FALSE_ALARM)
                  </button>
                </>
              )}
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
