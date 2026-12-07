import React, { useCallback, useEffect, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

function authHeaders() {
  const token = localStorage.getItem("access_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

const HEALTH_STYLE = {
  ONLINE_HEALTHY: "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40",
  ONLINE_DEGRADED: "bg-amber-500/20 text-amber-300 border border-amber-500/40",
  OFFLINE: "bg-red-500/20 text-red-400 border border-red-500/40",
};

export default function DevicesPage() {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadDevices = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/devices`, { headers: authHeaders() });
      if (res.ok) setDevices(await res.json());
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDevices();
    const timer = setInterval(loadDevices, 15000);
    return () => clearInterval(timer);
  }, [loadDevices]);

  return (
    <div className="space-y-5 text-slate-100">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Sức khỏe Thiết bị Camera (Edge Heartbeat)</h1>
          <p className="text-sm text-slate-400">
            Tự động làm mới mỗi 15 giây • Phân loại ONLINE_HEALTHY / ONLINE_DEGRADED / OFFLINE (&gt;60s)
          </p>
        </div>
        <button
          onClick={loadDevices}
          className="rounded-lg border border-slate-700 bg-[#101726] px-3 py-1.5 text-xs font-semibold hover:border-cyan-500"
        >
          Làm mới
        </button>
      </div>

      <div className="rounded-xl border border-slate-800 bg-[#101726] p-4 overflow-x-auto">
        {loading ? (
          <p className="text-sm text-slate-400">Đang tải danh sách thiết bị...</p>
        ) : devices.length === 0 ? (
          <p className="text-sm text-slate-400">Chưa có thiết bị camera nào được đăng ký.</p>
        ) : (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-2.5 pr-3">Mã Thiết bị</th>
                <th className="py-2.5 pr-3">Biển số Xe</th>
                <th className="py-2.5 pr-3">FPS</th>
                <th className="py-2.5 pr-3">Outbox Pending</th>
                <th className="py-2.5 pr-3">Heartbeat gần nhất</th>
                <th className="py-2.5">Sức khỏe</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {devices.map((d) => (
                <tr key={d.id} className="hover:bg-slate-900/40">
                  <td className="py-2.5 pr-3 font-mono font-bold text-cyan-300">{d.device_code}</td>
                  <td className="py-2.5 pr-3">{d.license_plate || "Chưa gắn xe"}</td>
                  <td className="py-2.5 pr-3 font-mono">{d.last_fps.toFixed(1)}</td>
                  <td className="py-2.5 pr-3 font-mono">{d.outbox_pending}</td>
                  <td className="py-2.5 pr-3 text-xs text-slate-300">
                    {d.last_heartbeat_at ? new Date(d.last_heartbeat_at).toLocaleString("vi-VN") : "Chưa có"}
                  </td>
                  <td className="py-2.5">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${HEALTH_STYLE[d.health_status] || ""}`}>
                      {d.health_status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
