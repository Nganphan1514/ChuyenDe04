import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { api } from "../../services/api";
import { formatTime, fromScheduleField, toScheduleField } from "../../services/fleetTime";
import { ActionDialog, button, card, driverOptions, Field, ListStatus, primary } from "./opsShared";

const statuses = { SCHEDULED: "Đã lên lịch", IN_PROGRESS: "Đang chạy", COMPLETED: "Đã hoàn thành", CANCELLED: "Đã hủy" };

function ScheduleForm({ schedule, drivers, vehicles, onClose, onSaved }) {
  async function save(input) {
    const start = fromScheduleField(input.get("start_time"));
    const end = fromScheduleField(input.get("end_time"));
    const route = input.get("route_name").trim();
    if (route.length < 2) return "Tên tuyến cần ít nhất 2 ký tự.";
    if (!(end > start)) return "Giờ kết thúc phải sau giờ khởi hành.";
    const payload = {
      route_name: route,
      driver_id: Number(input.get("driver_id")),
      vehicle_id: Number(input.get("vehicle_id")),
      start_time: new Date(start).toISOString(),
      end_time: new Date(end).toISOString(),
    };
    try {
      if (schedule) await api.put(`/schedules/${schedule.id}`, { ...payload, status: input.get("status") });
      else await api.post("/schedules", payload);
    } catch (error) {
      if (error.response?.status === 409) return "Trùng ca. Xe hoặc tài xế đã có lịch trong khung giờ này. Hãy đổi giờ, xe hoặc tài xế.";
      if (error.response?.status === 404) return "Lịch, xe hoặc tài xế không còn trong danh sách. Hãy tải lại trang.";
      throw error;
    }
  }

  return (
    <ActionDialog title={schedule ? "Sửa lịch chạy" : "Tạo lịch chạy"} onClose={onClose} onSubmit={save} onSaved={onSaved}>
      <Field label="Tên tuyến" name="route_name" defaultValue={schedule?.route_name} required minLength={2} maxLength={160} />
      <Field label="Tài xế" name="driver_id" options={[["", "Chọn tài xế"], ...driverOptions(drivers)]} defaultValue={schedule?.driver_id ?? ""} required />
      <Field label="Phương tiện" name="vehicle_id" options={[["", "Chọn xe"], ...vehicles.map((vehicle) => [vehicle.id, vehicle.license_plate])]} defaultValue={schedule?.vehicle_id ?? ""} required />
      <Field label="Khởi hành (giờ Việt Nam)" name="start_time" type="datetime-local" step={1} defaultValue={toScheduleField(schedule?.start_time)} required />
      <Field label="Kết thúc (giờ Việt Nam)" name="end_time" type="datetime-local" step={1} defaultValue={toScheduleField(schedule?.end_time)} required />
      {schedule && <Field label="Trạng thái" name="status" options={Object.entries(statuses)} defaultValue={schedule.status} />}
    </ActionDialog>
  );
}

export default function SchedulesPage() {
  const schedules = useResource("/schedules");
  const drivers = useResource("/drivers");
  const vehicles = useResource("/vehicles");
  const canSchedule = Boolean(drivers.data?.length && vehicles.data?.length);
  const [form, setForm] = useState(null);
  const [cancelling, setCancelling] = useState(null);
  const [notice, setNotice] = useState("");

  function complete(message) {
    setForm(null);
    setCancelling(null);
    schedules.reload();
    setNotice(message);
  }

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Quản lý lịch chạy</h1>
        <button type="button" className={primary} disabled={!canSchedule} onClick={() => setForm({})}>Tạo lịch chạy</button>
      </div>
      {notice && <p className="text-emerald-300" role="status">{notice}</p>}
      {!canSchedule && <><ListStatus resource={drivers} label="tài xế" /><ListStatus resource={vehicles} label="phương tiện" /></>}
      <ListStatus resource={schedules} label="lịch chạy" />
      <ul className="grid gap-3 xl:grid-cols-2">
        {schedules.data?.map((schedule) => (
          <li key={schedule.id} className={`${card} space-y-2`}>
            <h2 className="font-semibold">{schedule.route_name}</h2>
            <p className="text-sm text-muted">{schedule.driver_name || "Tài xế không rõ"} · {schedule.license_plate || "Chưa có biển số"}</p>
            <p className="text-sm">Khởi hành {formatTime(schedule.start_time)}</p>
            <p className="text-sm">Kết thúc {formatTime(schedule.end_time)}</p>
            <p className="text-sm text-sky-300">{statuses[schedule.status] || schedule.status}</p>
            <div className="flex flex-wrap gap-2">
              <button type="button" className={button} disabled={!canSchedule} onClick={() => setForm({ schedule })}>Sửa lịch</button>
              {["SCHEDULED", "IN_PROGRESS"].includes(schedule.status) && <button type="button" className={button + " text-red-300"} onClick={() => setCancelling(schedule)}>Hủy lịch</button>}
            </div>
          </li>
        ))}
      </ul>
      {form && <ScheduleForm schedule={form.schedule} drivers={drivers.data} vehicles={vehicles.data} onClose={() => setForm(null)} onSaved={() => complete(form.schedule ? "Đã cập nhật lịch chạy." : "Đã tạo lịch chạy.")} />}
      {cancelling && <ActionDialog title="Hủy lịch chạy" action="Xác nhận hủy lịch" onClose={() => setCancelling(null)} onSaved={() => complete("Đã hủy lịch chạy.")}
        onSubmit={async () => { await api.put(`/schedules/${cancelling.id}`, { status: "CANCELLED" }); }}>
        <p>Bạn muốn hủy chuyến <strong>{cancelling.route_name}</strong>?</p>
      </ActionDialog>}
    </section>
  );
}
