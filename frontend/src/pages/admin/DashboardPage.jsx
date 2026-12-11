import React, { useCallback, useEffect, useState } from "react";
import { useAlertStream } from "../../hooks/useAlertStream";

import { useAuth } from "../../context/AuthContext";
import { api, API_BASE } from "../../services/api";

function playAlertBeep() {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sawtooth";
    osc.frequency.value = 920;
    gain.gain.value = 0.08;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    setTimeout(() => {
      osc.stop();
      ctx.close();
    }, 320);
  } catch {
    // Ignore autoplay restriction
  }
}

export default function DashboardPage() {
  const [alerts, setAlerts] = useState([]);
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const { accessToken: token } = useAuth();

  const loadOverview = useCallback(async () => {
    try {
      const [alertsResult, devicesResult] = await Promise.allSettled([api.get("/alerts"), api.get("/devices")]);
      if (alertsResult.status === "fulfilled") setAlerts(alertsResult.value.data);
      if (devicesResult.status === "fulfilled") setDevices(devicesResult.value.data);
      setError(alertsResult.status === "rejected" || devicesResult.status === "rejected");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadOverview();
  }, [loadOverview]);

  const handleAlertCreated = useCallback((alert) => {
    setAlerts((prev) => [alert, ...prev.filter((a) => a.id !== alert.id)]);
    playAlertBeep();
  }, []);

  const handleAlertUpdated = useCallback((alert) => {
    setAlerts((prev) => prev.map((a) => (a.id === alert.id ? alert : a)));
  }, []);

  const { connected, latestAlert, dismissLatestAlert } = useAlertStream({
    onAlertCreated: handleAlertCreated,
    onAlertUpdated: handleAlertUpdated,
  });

  const newAlertsCount = alerts.filter((a) => a.status === "NEW").length;
  const healthyDevices = devices.filter((d) => d.health_status === "ONLINE_HEALTHY").length;
  const offlineDevices = devices.filter((d) => d.health_status === "OFFLINE").length;

  return (
    <div className="space-y-6 text-slate-100">
      {error && <p className="text-red-300" role="alert">Không thể tải đầy đủ dữ liệu tổng quan.</p>}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Trung tâm Điều hành Đội xe (Live SSE)</h1>
          <p className="text-sm text-slate-400">Giám sát cảnh báo buồn ngủ & sức khỏe camera thời gian thực</p>
        </div>
        <span
          className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold ${
            connected
              ? "bg-emerald-500/15 text-emerald-400 border border-emerald-500/40"
              : "bg-amber-500/15 text-amber-400 border border-amber-500/40"
          }`}
        >
          <span className={`h-2 w-2 rounded-full ${connected ? "bg-emerald-400" : "bg-amber-400"}`} />
          {connected ? "SSE Realtime Connected" : "Đang kết nối SSE..."}
        </span>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <div className="rounded-xl border border-slate-800 bg-[#101726] p-4">
          <div className="text-xs text-slate-400">Cảnh báo chưa xử lý (NEW)</div>
          <div className="mt-1 text-3xl font-extrabold text-red-400">{newAlertsCount}</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-[#101726] p-4">
          <div className="text-xs text-slate-400">Tổng cảnh báo gần đây</div>
          <div className="mt-1 text-3xl font-extrabold text-slate-100">{alerts.length}</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-[#101726] p-4">
          <div className="text-xs text-slate-400">Camera Online Healthy</div>
          <div className="mt-1 text-3xl font-extrabold text-emerald-400">
            {healthyDevices} / {devices.length}
          </div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-[#101726] p-4">
          <div className="text-xs text-slate-400">Camera Offline (&gt;60s)</div>
          <div className="mt-1 text-3xl font-extrabold text-amber-400">{offlineDevices}</div>
        </div>
      </div>

      {/* Live Alerts Table */}
      <div className="rounded-xl border border-slate-800 bg-[#101726] p-5">
        <h2 className="mb-3 text-lg font-semibold">Cảnh báo mới nhất</h2>
        {loading ? (
          <p className="text-sm text-slate-400">Đang tải dữ liệu...</p>
        ) : alerts.length === 0 ? (
          <p className="text-sm text-slate-400">Chưa có cảnh báo nào được ghi nhận.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
                <tr>
                  <th className="py-2.5 pr-3">Thời gian</th>
                  <th className="py-2.5 pr-3">Xe</th>
                  <th className="py-2.5 pr-3">Tài xế</th>
                  <th className="py-2.5 pr-3">Loại</th>
                  <th className="py-2.5 pr-3">PERCLOS</th>
                  <th className="py-2.5">Trạng thái</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {alerts.slice(0, 10).map((alert) => (
                  <tr key={alert.id} className="hover:bg-slate-900/50">
                    <td className="py-2.5 pr-3 text-slate-300">
                      {new Date(alert.occurred_at).toLocaleString("vi-VN")}
                    </td>
                    <td className="py-2.5 pr-3 font-medium">{alert.license_plate || alert.device_code || "—"}</td>
                    <td className="py-2.5 pr-3">{alert.driver_name || "Chưa gán"}</td>
                    <td className="py-2.5 pr-3">
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                          alert.alert_type === "DROWSY"
                            ? "bg-red-500/20 text-red-400"
                            : "bg-amber-500/20 text-amber-300"
                        }`}
                      >
                        {alert.alert_type}
                      </span>
                    </td>
                    <td className="py-2.5 pr-3 font-mono">
                      {alert.perclos_value != null ? `${(alert.perclos_value * 100).toFixed(1)}%` : "—"}
                    </td>
                    <td className="py-2.5">
                      <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-xs font-semibold">
                        {alert.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Live SSE Toast Popup */}
      {latestAlert && (
        <div className="fixed bottom-5 right-5 z-50 w-96 max-w-[92vw] rounded-xl border border-red-500 bg-[#1B0F14] p-4 shadow-2xl">
          <div className="flex items-start justify-between gap-2">
            <div className="font-bold text-red-400">🚨 CẢNH BÁO REALTIME — {latestAlert.alert_type}</div>
            <button onClick={dismissLatestAlert} className="text-xs text-slate-400 hover:text-white">
              Đóng
            </button>
          </div>
          <p className="mt-1 text-xs text-slate-300">
            Xe {latestAlert.license_plate || latestAlert.device_code} • Tài xế:{" "}
            {latestAlert.driver_name || "Chưa gán"} • EAR: {latestAlert.ear_value ?? "—"}
          </p>
          {latestAlert.snapshot_path && (
            <img
              src={`${API_BASE}/snapshots/${latestAlert.snapshot_path}?token=${encodeURIComponent(token)}`}
              alt="Violation snapshot"
              className="mt-3 max-h-40 w-full rounded-lg border border-slate-700 object-cover"
            />
          )}
        </div>
      )}
    </div>
  );
}
