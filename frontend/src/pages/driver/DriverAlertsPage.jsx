import { useEffect, useState } from "react";
import { api } from "../../services/api";
import { button, card, DriverPage, formatTime, ResourceStatus, useDriverResource } from "./driverShared";

const types = { DROWSY: "Buồn ngủ", DISTRACTED: "Mất tập trung", FATIGUED: "Mệt mỏi", FACE_LOST: "Không thấy khuôn mặt" };
const severities = { LOW: "Thấp", MEDIUM: "Trung bình", HIGH: "Cao", CRITICAL: "Nghiêm trọng" };
const statuses = { NEW: "Mới", ACKNOWLEDGED: "Đã tiếp nhận", RESOLVED: "Đã xử lý", FALSE_ALARM: "Cảnh báo nhầm" };

function DriverSnapshot({ filename }) {
  const [image, setImage] = useState(null);
  const [error, setError] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    let imageUrl;
    api.get(`/snapshots/${encodeURIComponent(filename)}`, { responseType: "blob", signal: controller.signal })
      .then(({ data }) => {
        if (controller.signal.aborted) return;
        imageUrl = URL.createObjectURL(data);
        setImage(imageUrl);
      })
      .catch(() => {
        if (!controller.signal.aborted) setError(true);
      });
    return () => {
      controller.abort();
      if (imageUrl) URL.revokeObjectURL(imageUrl);
    };
  }, [filename, attempt]);

  if (error) return (
    <>
      <p className="mt-2 text-sm text-red-300" role="alert">Không thể tải ảnh cảnh báo.</p>
      <button className={button} type="button" onClick={() => { setError(false); setImage(null); setAttempt((value) => value + 1); }}>Thử lại</button>
    </>
  );
  if (!image) return <p className="mt-2 text-sm text-muted" role="status">Đang tải ảnh…</p>;
  return <img className="mt-2 w-full rounded-xl" src={image} alt="Ảnh tại thời điểm cảnh báo" onError={() => setError(true)} />;
}

export default function DriverAlertsPage() {
  const alerts = useDriverResource("/alerts/me");
  const [openId, setOpenId] = useState(null);
  return (
    <DriverPage title="Lịch sử cảnh báo">
      <ResourceStatus resource={alerts} label="cảnh báo" />
      {alerts.data?.length === 0 && <p className={card}>Bạn chưa có cảnh báo.</p>}
      <ul className="grid gap-3">
        {alerts.data?.map((alert) => (
          <li className={card} key={alert.id}>
            <h2 className="font-semibold">{types[alert.alert_type] || alert.alert_type}</h2>
            <p className="mt-1 text-sm text-muted">{severities[alert.severity] || alert.severity} · {statuses[alert.status] || alert.status}</p>
            <p className="mt-1 text-sm">{formatTime(alert.occurred_at)}{alert.license_plate && ` · ${alert.license_plate}`}</p>
            {alert.snapshot_path && (
              <>
                <button className={`${button} mt-3`} type="button" aria-expanded={openId === alert.id} onClick={() => setOpenId(openId === alert.id ? null : alert.id)}>
                  {openId === alert.id ? "Ẩn ảnh" : "Xem ảnh cảnh báo"}
                </button>
                {openId === alert.id && <DriverSnapshot filename={alert.snapshot_path} />}
              </>
            )}
          </li>
        ))}
      </ul>
    </DriverPage>
  );
}
