import { useState } from "react";
import DataTable from "../../components/DataTable";
import Modal from "../../components/Modal";
import ResourceStatus from "../../components/ResourceStatus";
import StatusBadge from "../../components/StatusBadge";
import { useResource } from "../../hooks/useResource";
import { api } from "../../services/api";
import { formatTime } from "../../services/fleetTime";

export default function DevicesPage() {
  const devices = useResource("/devices", { pollMs: 15000 });
  const vehicles = useResource("/vehicles");

  const [showCreate, setShowCreate] = useState(false);
  const [deviceCode, setDeviceCode] = useState("");
  const [vehicleId, setVehicleId] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState("");
  const [createdKey, setCreatedKey] = useState(null);
  const [copied, setCopied] = useState(false);

  const [editing, setEditing] = useState(null);
  const [editVehicleId, setEditVehicleId] = useState("");

  async function handleCreate(event) {
    event.preventDefault();
    setFormError("");
    setSubmitting(true);
    try {
      const { data } = await api.post("/devices", {
        device_code: deviceCode.trim().toUpperCase(),
        vehicle_id: vehicleId ? Number(vehicleId) : null,
      });
      setCreatedKey({ code: data.device.device_code, key: data.device_key });
      setCopied(false);
      setDeviceCode("");
      setVehicleId("");
      setShowCreate(false);
      devices.reload();
    } catch (err) {
      setFormError(err.response?.data?.detail || "Không thể đăng ký thiết bị camera.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleUpdateVehicle(event) {
    event.preventDefault();
    if (!editing) return;
    setFormError("");
    setSubmitting(true);
    try {
      await api.put(`/devices/${editing.id}`, {
        vehicle_id: editVehicleId ? Number(editVehicleId) : null,
      });
      setEditing(null);
      devices.reload();
    } catch (err) {
      setFormError(err.response?.data?.detail || "Không thể cập nhật xe gắn camera.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(device) {
    if (!window.confirm(`Xóa thiết bị ${device.device_code}?`)) return;
    try {
      await api.delete(`/devices/${device.id}`);
      devices.reload();
    } catch (err) {
      setFormError(err.response?.data?.detail || "Không thể xóa thiết bị.");
    }
  }

  function copyKey() {
    if (!createdKey?.key) return;
    navigator.clipboard?.writeText(createdKey.key).then(() => setCopied(true)).catch(() => {});
  }

  return (
    <div className="space-y-5 text-slate-100">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Sức khỏe Thiết bị Camera (Edge Heartbeat)</h1>
          <p className="text-sm text-slate-400">
            Tự động làm mới mỗi 15 giây • Phân loại ONLINE_HEALTHY / ONLINE_DEGRADED / OFFLINE (&gt;60s)
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => { setFormError(""); setShowCreate(true); }}
            className="min-h-11 rounded-lg bg-cyan-500 px-3.5 py-2 text-xs font-bold text-slate-950 hover:bg-cyan-400"
          >
            + Đăng ký Camera
          </button>
          <button
            type="button"
            onClick={devices.reload}
            className="min-h-11 rounded-lg border border-slate-700 bg-[#101726] px-3 py-1.5 text-xs font-semibold hover:border-cyan-500"
          >
            Làm mới
          </button>
        </div>
      </div>

      {createdKey && (
        <div className="rounded-xl border border-amber-500/50 bg-amber-950/30 p-4 text-sm">
          <p className="font-semibold text-amber-200">
            Khóa API của thiết bị {createdKey.code} (chỉ hiển thị 1 lần duy nhất):
          </p>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <code className="rounded bg-slate-950 px-3 py-1.5 font-mono text-xs text-cyan-300">
              {createdKey.key}
            </code>
            <button
              type="button"
              onClick={copyKey}
              className="rounded-lg border border-cyan-500/60 px-3 py-1.5 text-xs font-semibold text-cyan-200 hover:bg-cyan-500/10"
            >
              {copied ? "Đã sao chép" : "Sao chép Key"}
            </button>
            <button
              type="button"
              onClick={() => setCreatedKey(null)}
              className="text-xs text-slate-400 hover:text-slate-200"
            >
              Đóng
            </button>
          </div>
          <p className="mt-1.5 text-xs text-slate-400">
            Dán vào biến <code className="font-mono">EDGE_DEVICE_KEY</code> trong file <code className="font-mono">.env</code> của thiết bị biên.
          </p>
        </div>
      )}

      {formError && !showCreate && !editing && (
        <p className="rounded-lg border border-red-500/40 bg-red-950/30 p-3 text-sm text-red-200" role="alert">
          {formError}
        </p>
      )}

      <ResourceStatus resource={devices} label="danh sách thiết bị" emptyMessage="Chưa có thiết bị camera nào được đăng ký." />
      {devices.data?.length > 0 && (
        <div className="rounded-xl border border-line bg-card">
          <DataTable
            label="Thiết bị camera"
            columns={["Mã thiết bị", "Biển số xe", "FPS", "Outbox Pending", "Heartbeat gần nhất", "Sức khỏe", "Thao tác"]}
          >
            {devices.data.map((d) => (
              <tr key={d.id} className="hover:bg-slate-900/40">
                <td className="py-2.5 pr-3 font-mono font-bold text-cyan-300">{d.device_code}</td>
                <td className="py-2.5 pr-3">{d.license_plate || "Chưa gắn xe"}</td>
                <td className="py-2.5 pr-3 font-mono">{d.last_fps?.toFixed(1) ?? "—"}</td>
                <td className="py-2.5 pr-3 font-mono">{d.outbox_pending}</td>
                <td className="py-2.5 pr-3 text-xs text-slate-300">
                  {d.last_heartbeat_at ? formatTime(d.last_heartbeat_at) : "Chưa có"}
                </td>
                <td className="py-2.5 pr-3">
                  <StatusBadge status={d.health_status} />
                </td>
                <td className="py-2.5">
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => {
                        setFormError("");
                        setEditing(d);
                        setEditVehicleId(d.vehicle_id ? String(d.vehicle_id) : "");
                      }}
                      className="rounded border border-slate-700 px-2.5 py-1 text-xs hover:border-cyan-400"
                    >
                      Gán xe
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDelete(d)}
                      className="rounded border border-red-700/60 px-2.5 py-1 text-xs text-red-300 hover:bg-red-950/50"
                    >
                      Xóa
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </DataTable>
        </div>
      )}

      {showCreate && (
        <Modal title="Đăng ký thiết bị Camera mới" onClose={() => setShowCreate(false)}>
          <form className="space-y-4" onSubmit={handleCreate}>
            <label className="block text-sm">
              Mã thiết bị (VD: CAM-02)
              <input
                className="mt-1 w-full rounded-lg border border-line bg-slate-950 px-3 py-2 text-sm text-ink"
                value={deviceCode}
                onChange={(e) => setDeviceCode(e.target.value)}
                required
                minLength={3}
                maxLength={50}
                placeholder="CAM-02"
              />
            </label>
            <label className="block text-sm">
              Gắn phương tiện (tùy chọn)
              <select
                className="mt-1 w-full rounded-lg border border-line bg-slate-950 px-3 py-2 text-sm text-ink"
                value={vehicleId}
                onChange={(e) => setVehicleId(e.target.value)}
              >
                <option value="">-- Chưa gắn xe --</option>
                {(vehicles.data || []).map((v) => (
                  <option key={v.id} value={v.id}>{v.license_plate} ({v.model})</option>
                ))}
              </select>
            </label>
            {formError && <p className="text-sm text-red-300" role="alert">{formError}</p>}
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowCreate(false)} className="rounded-lg border border-line px-4 py-2 text-xs">
                Hủy
              </button>
              <button type="submit" disabled={submitting} className="rounded-lg bg-cyan-500 px-4 py-2 text-xs font-bold text-slate-950">
                {submitting ? "Đang tạo..." : "Đăng ký"}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {editing && (
        <Modal title={`Gán xe cho ${editing.device_code}`} onClose={() => setEditing(null)}>
          <form className="space-y-4" onSubmit={handleUpdateVehicle}>
            <label className="block text-sm">
              Chọn phương tiện
              <select
                className="mt-1 w-full rounded-lg border border-line bg-slate-950 px-3 py-2 text-sm text-ink"
                value={editVehicleId}
                onChange={(e) => setEditVehicleId(e.target.value)}
              >
                <option value="">-- Tháo khỏi xe --</option>
                {(vehicles.data || []).map((v) => (
                  <option key={v.id} value={v.id}>{v.license_plate} ({v.model})</option>
                ))}
              </select>
            </label>
            {formError && <p className="text-sm text-red-300" role="alert">{formError}</p>}
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setEditing(null)} className="rounded-lg border border-line px-4 py-2 text-xs">
                Hủy
              </button>
              <button type="submit" disabled={submitting} className="rounded-lg bg-cyan-500 px-4 py-2 text-xs font-bold text-slate-950">
                {submitting ? "Đang lưu..." : "Lưu thay đổi"}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
