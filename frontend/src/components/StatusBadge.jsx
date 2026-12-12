const tones = {
  danger: "border-red-500/40 bg-red-500/15 text-red-300",
  warning: "border-amber-500/40 bg-amber-500/15 text-amber-300",
  success: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
  neutral: "border-line bg-modal text-slate-200",
};

const statusTones = {
  NEW: "danger",
  ACKNOWLEDGED: "warning",
  RESOLVED: "success",
  COMPLETED: "success",
  IN_PROGRESS: "warning",
  ONLINE_HEALTHY: "success",
  ONLINE_DEGRADED: "warning",
  OFFLINE: "danger",
};

export default function StatusBadge({ status, tone = statusTones[status] || "neutral", children }) {
  return (
    <span className={`inline-block max-w-full break-words rounded-full border px-2.5 py-0.5 text-xs font-semibold ${tones[tone]}`}>
      {children ?? status ?? "—"}
    </span>
  );
}
