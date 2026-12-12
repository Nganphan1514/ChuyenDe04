import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../services/api";
import { useAuth } from "../../context/AuthContext";
import { button, card, DriverPage, formatTime, ScheduleDetails, timestamp } from "./driverShared";

export default function DriverHomePage() {
  const { user } = useAuth();
  const schedules = useResource("/schedules/me");
  const notifications = useResource("/notifications/me");
  const [readingId, setReadingId] = useState(null);
  const [readError, setReadError] = useState(null);
  const now = Date.now();
  const trips = [...(schedules.data || [])].sort((first, second) => timestamp(first.start_time) - timestamp(second.start_time));
  const next = trips.find((trip) => trip.status === "SCHEDULED" && timestamp(trip.start_time) >= now);
  const active = trips.find((trip) => trip.status === "IN_PROGRESS");
  const assigned = active || next;
  const unread = notifications.data?.filter((item) => !item.is_read).length;

  async function markRead(id) {
    setReadingId(id);
    setReadError(null);
    try {
      const { data } = await api.patch(`/notifications/${id}/read`);
      notifications.setData((items) => items.map((item) => item.id === id ? data : item));
    } catch {
      setReadError(id);
    } finally {
      setReadingId(null);
    }
  }

  return (
    <DriverPage title="Trang chủ tài xế">
      <p className="break-words text-muted">Xin chào, {user.full_name || user.username}</p>
      <section className={card}>
        <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-semibold">Xe và chuyến chạy</h2>
          <Link className={button} to="/driver/schedules">Xem lịch chạy</Link>
        </div>
        <ResourceStatus resource={schedules} label="lịch chạy" />
        {schedules.data && (
          <div className="space-y-3">
            <div>
              <h3 className="mb-1 text-sm text-muted">{active ? "Xe đang chạy" : "Xe theo lịch sắp tới"}</h3>
              <p className="font-semibold">{assigned?.license_plate || "Chưa có thông tin xe"}</p>
            </div>
            <div>
              <h3 className="mb-1 text-sm text-muted">Chuyến sắp tới</h3>
              {next ? <ScheduleDetails trip={next} /> : <p>Chưa có chuyến sắp tới.</p>}
            </div>
          </div>
        )}
      </section>
      <section className={card} aria-labelledby="driver-notifications-title">
        <h2 className="mb-2 text-lg font-semibold" id="driver-notifications-title">Thông báo</h2>
        <ResourceStatus resource={notifications} label="thông báo" />
        {notifications.data && (
          <>
            <p className="text-sm text-muted" aria-live="polite">{unread} thông báo chưa đọc</p>
            {notifications.data.length === 0 && <p className="mt-2">Chưa có thông báo.</p>}
            <ul className="divide-y divide-line">
              {notifications.data.map((item) => (
                <li key={item.id} className="space-y-2 py-3">
                  <h3 className="font-semibold">{item.title}</h3>
                  <p className="whitespace-pre-wrap text-sm">{item.message}</p>
                  <p className="text-sm text-muted">{formatTime(item.created_at)} · {item.is_read ? "Đã đọc" : "Chưa đọc"}</p>
                  {!item.is_read && <button className={button} type="button" disabled={readingId !== null} onClick={() => markRead(item.id)}>
                    {readingId === item.id ? "Đang cập nhật…" : "Đánh dấu đã đọc"}
                  </button>}
                  {readError === item.id && <p className="text-sm text-red-300" role="alert">Không thể cập nhật thông báo. Hãy thử lại.</p>}
                </li>
              ))}
            </ul>
          </>
        )}
      </section>
    </DriverPage>
  );
}
