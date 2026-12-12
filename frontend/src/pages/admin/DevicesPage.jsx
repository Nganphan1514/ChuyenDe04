import DataTable from "../../components/DataTable";
import ResourceStatus from "../../components/ResourceStatus";
import StatusBadge from "../../components/StatusBadge";
import { useResource } from "../../hooks/useResource";
import { formatTime } from "../../services/fleetTime";

export default function DevicesPage() {
  const devices = useResource("/devices", { pollMs: 15000 });

  return (
    <div className="space-y-5 text-slate-100">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Sức khỏe Thiết bị Camera (Edge Heartbeat)</h1>
          <p className="text-sm text-slate-400">
            Tự động làm mới mỗi 15 giây • Phân loại ONLINE_HEALTHY / ONLINE_DEGRADED / OFFLINE (&gt;60s)
          </p>
        </div>
        <button
          type="button"
          onClick={devices.reload}
          className="min-h-11 rounded-lg border border-slate-700 bg-[#101726] px-3 py-1.5 text-xs font-semibold hover:border-cyan-500"
        >
          Làm mới
        </button>
      </div>

      <ResourceStatus resource={devices} label="danh sách thiết bị" emptyMessage="Chưa có thiết bị camera nào được đăng ký." />
      {devices.data?.length > 0 && (
        <div className="rounded-xl border border-line bg-card">
          <DataTable label="Thiết bị camera" columns={["Mã thiết bị", "Biển số xe", "FPS", "Outbox Pending", "Heartbeat gần nhất", "Sức khỏe"]}>
            {devices.data.map((d) => (
              <tr key={d.id} className="hover:bg-slate-900/40">
                <td className="py-2.5 pr-3 font-mono font-bold text-cyan-300">{d.device_code}</td>
                <td className="py-2.5 pr-3">{d.license_plate || "Chưa gắn xe"}</td>
                <td className="py-2.5 pr-3 font-mono">{d.last_fps?.toFixed(1) ?? "—"}</td>
                <td className="py-2.5 pr-3 font-mono">{d.outbox_pending}</td>
                <td className="py-2.5 pr-3 text-xs text-slate-300">
                  {d.last_heartbeat_at ? formatTime(d.last_heartbeat_at) : "Chưa có"}
                </td>
                <td className="py-2.5">
                  <StatusBadge status={d.health_status} />
                </td>
              </tr>
            ))}
          </DataTable>
        </div>
      )}
    </div>
  );
}
