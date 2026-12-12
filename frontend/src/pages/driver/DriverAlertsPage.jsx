import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import AlertSnapshot from "../../components/AlertSnapshot";
import StatusBadge from "../../components/StatusBadge";
import { button, card, DriverPage, formatTime } from "./driverShared";

const types = { DROWSY: "Buồn ngủ", DISTRACTED: "Mất tập trung", FATIGUED: "Mệt mỏi", FACE_LOST: "Không thấy khuôn mặt" };
const severities = { LOW: "Thấp", MEDIUM: "Trung bình", HIGH: "Cao", CRITICAL: "Nghiêm trọng" };
const statuses = { NEW: "Mới", ACKNOWLEDGED: "Đã tiếp nhận", RESOLVED: "Đã xử lý", FALSE_ALARM: "Cảnh báo nhầm" };

export default function DriverAlertsPage() {
  const alerts = useResource("/alerts/me");
  const [openId, setOpenId] = useState(null);
  return (
    <DriverPage title="Lịch sử cảnh báo">
      <ResourceStatus resource={alerts} label="cảnh báo" emptyMessage="Bạn chưa có cảnh báo." />
      <ul className="grid gap-3">
        {alerts.data?.map((alert) => (
          <li className={card} key={alert.id}>
            <h2 className="font-semibold">{types[alert.alert_type] || alert.alert_type}</h2>
            <p className="mt-1 text-sm text-muted">{severities[alert.severity] || alert.severity} <StatusBadge status={alert.status}>{statuses[alert.status]}</StatusBadge></p>
            <p className="mt-1 text-sm">{formatTime(alert.occurred_at)}{alert.license_plate && ` · ${alert.license_plate}`}</p>
            {alert.snapshot_path && (
              <>
                <button className={`${button} mt-3`} type="button" aria-expanded={openId === alert.id} onClick={() => setOpenId(openId === alert.id ? null : alert.id)}>
                  {openId === alert.id ? "Ẩn ảnh" : "Xem ảnh cảnh báo"}
                </button>
                {openId === alert.id && <AlertSnapshot key={alert.snapshot_path} filename={alert.snapshot_path} />}
              </>
            )}
          </li>
        ))}
      </ul>
    </DriverPage>
  );
}
