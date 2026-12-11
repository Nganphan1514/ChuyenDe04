import { useEffect, useState } from "react";
import { api } from "../../services/api";

export const card = "min-w-0 break-words rounded-2xl border border-line bg-card p-4 sm:p-5";
export const button = "inline-flex min-h-11 items-center justify-center rounded-xl border border-line px-3 py-2 text-sm font-semibold text-ink hover:bg-modal disabled:opacity-60";
export const primaryButton = "min-h-11 w-full rounded-xl bg-sky-400 px-3 py-2 font-semibold text-slate-950 hover:bg-sky-300 disabled:opacity-60";
export const field = "mt-2 block min-h-11 w-full rounded-xl border border-line bg-modal px-3 py-2 text-base text-ink";

const dateTime = new Intl.DateTimeFormat("vi-VN", {
  dateStyle: "short",
  timeStyle: "short",
  timeZone: "Asia/Ho_Chi_Minh",
});

export function timestamp(value) {
  if (!value) return NaN;
  return Date.parse(/(?:Z|[+-]\d{2}:?\d{2})$/i.test(value) ? value : value + "Z");
}

export function formatTime(value) {
  const time = timestamp(value);
  return Number.isFinite(time) ? dateTime.format(time) : "Chưa có thời gian";
}

export function useDriverResource(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    api.get(path, { signal: controller.signal })
      .then(({ data: result }) => {
        if (!controller.signal.aborted) setData(result);
      })
      .catch(() => {
        if (!controller.signal.aborted) setError(true);
      });
    return () => controller.abort();
  }, [path, attempt]);

  function retry() {
    setError(false);
    setAttempt((previous) => previous + 1);
  }

  return { data, setData, error, retry };
}

export function DriverPage({ title, children }) {
  return (
    <section className="space-y-4">
      <h1 className="break-words text-2xl font-bold">{title}</h1>
      {children}
    </section>
  );
}

export function ResourceStatus({ resource, label }) {
  if (resource.error) {
    return (
      <div className="space-y-2">
        <p role="alert" className="text-sm text-red-300">Không thể tải {label}.</p>
        <button type="button" className={button} onClick={resource.retry}>Thử lại</button>
      </div>
    );
  }
  return resource.data === null ? <p role="status" className="text-sm text-muted">Đang tải {label}…</p> : null;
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
      <p className="mt-1 text-sm text-muted">{trip.license_plate || "Chưa có biển số"} · {scheduleStatus[trip.status] || trip.status}</p>
      <dl className="mt-2 grid gap-1 text-sm">
        <div><dt className="inline text-muted">Khởi hành </dt><dd className="inline">{formatTime(trip.start_time)}</dd></div>
        <div><dt className="inline text-muted">Kết thúc </dt><dd className="inline">{formatTime(trip.end_time)}</dd></div>
      </dl>
    </>
  );
}
