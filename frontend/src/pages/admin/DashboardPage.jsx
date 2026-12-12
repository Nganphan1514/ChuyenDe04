import { useCallback, useEffect, useState } from "react";
import { useAlertStream } from "../../hooks/useAlertStream";

import AlertSnapshot from "../../components/AlertSnapshot";
import DataTable from "../../components/DataTable";
import ResourceStatus from "../../components/ResourceStatus";
import StatusBadge from "../../components/StatusBadge";
import { api } from "../../services/api";
import { formatTime } from "../../services/fleetTime";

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
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    Promise.allSettled([api.get("/alerts", { signal }), api.get("/devices", { signal })])
      .then(([alertsResult, devicesResult]) => {
        if (signal.aborted) return;
        if (alertsResult.status === "fulfilled") setAlerts(alertsResult.value.data);
        if (devicesResult.status === "fulfilled") setDevices(devicesResult.value.data);
        setError(alertsResult.status === "rejected" || devicesResult.status === "rejected");
        setLoading(false);
      });
    return () => controller.abort();
  }, [revision]);

  function reload() {
    setError(false);
    setLoading(true);
    setRevision((value) => value + 1);
  }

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
        <ResourceStatus resource={{ data: loading ? null : alerts, error, reload }}
          label="đầy đủ dữ liệu tổng quan" emptyMessage="Chưa có cảnh báo nào được ghi nhận." />
        {alerts.length > 0 && (
          <DataTable label="Cảnh báo mới nhất" columns={["Thời gian", "Xe", "Tài xế", "Loại", "PERCLOS", "Trạng thái"]}>
            {alerts.slice(0, 10).map((alert) => (
              <tr key={alert.id} className="hover:bg-slate-900/50">
                <td className="py-2.5 pr-3 text-slate-300">
                  {formatTime(alert.occurred_at)}
                </td>
                <td className="py-2.5 pr-3 font-medium">{alert.license_plate || alert.device_code || "—"}</td>
                <td className="py-2.5 pr-3">{alert.driver_name || "Chưa gán"}</td>
                <td className="py-2.5 pr-3">
                  <StatusBadge status={alert.alert_type} tone={alert.alert_type === "DROWSY" ? "danger" : "warning"} />
                </td>
                <td className="py-2.5 pr-3 font-mono">
                  {alert.perclos_value != null ? `${(alert.perclos_value * 100).toFixed(1)}%` : "—"}
                </td>
                <td className="py-2.5">
                  <StatusBadge status={alert.status} />
                </td>
              </tr>
            ))}
          </DataTable>
        )}
      </div>

      {/* Live SSE Toast Popup */}
      {latestAlert && (
        <div className="fixed inset-x-3 bottom-3 z-50 max-h-[80dvh] overflow-y-auto sm:inset-x-auto sm:bottom-5 sm:right-5 sm:w-96 rounded-xl border border-red-500 bg-[#1B0F14] p-4 shadow-2xl">
          <div className="flex items-start justify-between gap-2">
            <div role="alert" className="font-bold text-red-400">🚨 CẢNH BÁO REALTIME — {latestAlert.alert_type}</div>
            <button type="button" onClick={dismissLatestAlert} className="min-h-11 shrink-0 px-2 text-xs text-slate-400 hover:text-white">
              Đóng
            </button>
          </div>
          <p className="mt-1 text-xs text-slate-300">
            Xe {latestAlert.license_plate || latestAlert.device_code} • Tài xế:{" "}
            {latestAlert.driver_name || "Chưa gán"} • EAR: {latestAlert.ear_value ?? "—"}
          </p>
          {latestAlert.snapshot_path && (
            <AlertSnapshot key={latestAlert.snapshot_path} filename={latestAlert.snapshot_path} />
          )}
        </div>
      )}
    </div>
  );
}
