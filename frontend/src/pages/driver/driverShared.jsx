import { formatTime } from "../../services/fleetTime";

import StatusBadge from "../../components/StatusBadge";

export { formatTime, timestamp } from "../../services/fleetTime";

export const card = "min-w-0 break-words rounded-2xl border border-line bg-card p-4 sm:p-5";
export const button = "inline-flex min-h-11 items-center justify-center rounded-xl border border-line px-3 py-2 text-sm font-semibold text-ink hover:bg-modal disabled:opacity-60";
export const primaryButton = "min-h-11 w-full rounded-xl bg-sky-400 px-3 py-2 font-semibold text-slate-950 hover:bg-sky-300 disabled:opacity-60";
export const field = "mt-2 block min-h-11 w-full rounded-xl border border-line bg-modal px-3 py-2 text-base text-ink";

export function DriverPage({ title, children }) {
  return (
    <section className="space-y-4">
      <h1 className="break-words text-2xl font-bold">{title}</h1>
      {children}
    </section>
  );
}

const scheduleStatus = {
  SCHEDULED: "Đã lên lịch",
  IN_PROGRESS: "Đang chạy",
  COMPLETED: "Đã hoàn thành",
  CANCELLED: "Đã hủy",
};

export function ScheduleDetails({ trip }) {
  return (
    <>
      <p className="font-semibold">{trip.route_name}</p>
      <p className="mt-1 text-sm text-muted">{trip.license_plate || "Chưa có biển số"} <StatusBadge status={trip.status}>{scheduleStatus[trip.status]}</StatusBadge></p>
      <dl className="mt-2 grid gap-1 text-sm">
        <div><dt className="inline text-muted">Khởi hành </dt><dd className="inline">{formatTime(trip.start_time)}</dd></div>
        <div><dt className="inline text-muted">Kết thúc </dt><dd className="inline">{formatTime(trip.end_time)}</dd></div>
      </dl>
    </>
  );
}
