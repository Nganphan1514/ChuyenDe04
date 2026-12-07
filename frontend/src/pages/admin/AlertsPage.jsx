import React, { useCallback, useEffect, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

function authHeaders() {
  const token = localStorage.getItem("access_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

const STATUS_BADGE = {
  NEW: "bg-red-500/20 text-red-400 border border-red-500/40",
  ACKNOWLEDGED: "bg-amber-500/20 text-amber-300 border border-amber-500/40",
  RESOLVED: "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40",
  FALSE_ALARM: "bg-slate-600/30 text-slate-300 border border-slate-600",
};

export default function AlertsPage() {
  const [alerts, setAlerts] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [note, setNote] = useState("");
  const [error, setError] = useState("");

  const fetchAlerts = useCallback(async () => {
    const query = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : "";
    const res = await fetch(`${API_BASE}/alerts${query}`, { headers: authHeaders() });
    if (res.ok) setAlerts(await res.json());
  }, [statusFilter]);

  useEffect(() => {
    fetchAlerts();
  }, [fetchAlerts]);

  const handleTransition = async (alertId, targetStatus) => {
    setError("");
    const res = await fetch(`${API_BASE}/alerts/${alertId}/status`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ status: targetStatus, resolution_note: note || undefined }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setError(err.detail || "Không thể cập nhật trạng thái cảnh báo");
      return;
    }
    const updated = await res.json();
    setAlerts((prev) => prev.map((a) => (a.id === updated.id ? updated : a)));
    setSelectedAlert(updated);
    setNote("");
  };

  const token = localStorage.getItem("access_token") || "";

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
              onClick={() => setStatusFilter(st)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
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

      {error && (
        <div className="rounded-lg border border-red-500/40 bg-red-500/10 px-4 py-2 text-sm text-red-300">
          {error}
        </div>
      )}

      <div className="rounded-xl border border-slate-800 bg-[#101726] p-4 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
            <tr>
              <th className="py-2.5 pr-3">Thời gian</th>
              <th className="py-2.5 pr-3">Xe / Tài xế</th>
              <th className="py-2.5 pr-3">Loại</th>
              <th className="py-2.5 pr-3">Chỉ số</th>
              <th className="py-2.5 pr-3">Trạng thái</th>
              <th className="py-2.5">Thao tác</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {alerts.map((a) => (
              <tr key={a.id} className="hover:bg-slate-900/40">
                <td className="py-2.5 pr-3 text-slate-300">
                  {new Date(a.occurred_at).toLocaleString("vi-VN")}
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
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${STATUS_BADGE[a.status] || ""}`}>
                    {a.status}
                  </span>
                </td>
                <td className="py-2.5">
                  <button
                    onClick={() => {
                      setSelectedAlert(a);
                      setNote(a.resolution_note || "");
                    }}
                    className="rounded-lg bg-cyan-500/20 px-3 py-1 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/30"
                  >
                    Chi tiết / Xử lý
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Modal xem Snapshot & chuyển trạng thái */}
      {selectedAlert && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4">
          <div className="w-full max-w-xl rounded-2xl border border-slate-700 bg-[#0F172A] p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">Chi tiết Cảnh báo #{selectedAlert.id}</h2>
              <button onClick={() => setSelectedAlert(null)} className="text-sm text-slate-400 hover:text-white">
                Đóng
              </button>
            </div>

            {selectedAlert.snapshot_path ? (
              <img
                src={`${API_BASE}/snapshots/${selectedAlert.snapshot_path}?token=${encodeURIComponent(token)}`}
                alt="Snapshot"
                className="max-h-64 w-full rounded-xl border border-slate-700 object-contain bg-black"
              />
            ) : (
              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6 text-center text-xs text-slate-400">
                Không có ảnh snapshot đính kèm
              </div>
            )}

            <div className="grid grid-cols-2 gap-2 text-xs text-slate-300">
              <div>Loại: <strong>{selectedAlert.alert_type}</strong></div>
              <div>Trạng thái: <strong>{selectedAlert.status}</strong></div>
              <div>EAR: {selectedAlert.ear_value ?? "—"} | MAR: {selectedAlert.mar_value ?? "—"}</div>
              <div>Pitch: {selectedAlert.head_pitch ?? "—"}° | Yaw: {selectedAlert.head_yaw ?? "—"}°</div>
            </div>

            <div>
              <label className="mb-1 block text-xs text-slate-400">Ghi chú xử lý (lưu audit_logs)</label>
              <textarea
                rows={2}
                value={note}
                onChange={(e) => setNote(e.target.value)}
                placeholder="Ví dụ: Đã gọi nhắc tài xế tấp vào trạm dừng nghỉ..."
                className="w-full rounded-lg border border-slate-700 bg-[#090D16] p-2 text-sm text-slate-100"
              />
            </div>

            <div className="flex flex-wrap justify-end gap-2">
              {selectedAlert.status === "NEW" && (
                <button
                  onClick={() => handleTransition(selectedAlert.id, "ACKNOWLEDGED")}
                  className="rounded-lg bg-amber-500 px-3.5 py-2 text-xs font-bold text-slate-950"
                >
                  Xác nhận (ACK)
                </button>
              )}
              {(selectedAlert.status === "NEW" || selectedAlert.status === "ACKNOWLEDGED") && (
                <>
                  <button
                    onClick={() => handleTransition(selectedAlert.id, "RESOLVED")}
                    className="rounded-lg bg-emerald-500 px-3.5 py-2 text-xs font-bold text-slate-950"
                  >
                    Đã xử lý (RESOLVED)
                  </button>
                  <button
                    onClick={() => handleTransition(selectedAlert.id, "FALSE_ALARM")}
                    className="rounded-lg border border-slate-600 px-3.5 py-2 text-xs font-semibold text-slate-200"
                  >
                    Báo giả (FALSE_ALARM)
                  </button>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
