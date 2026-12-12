import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { api } from "../../services/api";
import { ActionDialog, button, card, driverOptions, Field, ListStatus, primary } from "./opsShared";

const statuses = { ACTIVE: "Hoạt động", MAINTENANCE: "Bảo trì", INACTIVE: "Ngừng hoạt động" };

function VehicleForm({ vehicle, drivers, onClose, onSaved }) {
  const assigned = Boolean(vehicle?.default_driver_id);
  const options = driverOptions(drivers);
  if (!assigned) options.unshift(["", "Chưa gán tài xế"]);

  async function save(input) {
    const plate = input.get("license_plate").trim().toUpperCase();
    const model = input.get("model").trim();
    const vehicleType = input.get("vehicle_type").trim();
    if (plate.length < 4 || model.length < 2 || !vehicleType) return "Hãy kiểm tra biển số, mẫu xe và loại xe.";
    const driverId = input.get("default_driver_id");
    const payload = { license_plate: plate, model, vehicle_type: vehicleType, status: input.get("status") };
    if (driverId) payload.default_driver_id = Number(driverId);
    try {
      if (vehicle) await api.put(`/vehicles/${vehicle.id}`, payload);
      else await api.post("/vehicles", payload);
    } catch (error) {
      if (error.response?.status === 409) return "Biển số này đã được sử dụng.";
      if (error.response?.status === 404) return "Xe hoặc tài xế không còn trong danh sách. Hãy tải lại trang.";
      throw error;
    }
  }

  return (
    <ActionDialog title={vehicle ? "Sửa phương tiện" : "Thêm phương tiện"} onClose={onClose} onSubmit={save} onSaved={onSaved}>
      <Field label="Biển số" name="license_plate" defaultValue={vehicle?.license_plate} required minLength={4} maxLength={20} />
      <Field label="Mẫu xe" name="model" defaultValue={vehicle?.model} required minLength={2} maxLength={100} />
      <Field label="Loại xe" name="vehicle_type" defaultValue={vehicle?.vehicle_type || "TRUCK"} required maxLength={50} />
      <Field label="Trạng thái" name="status" options={Object.entries(statuses)} defaultValue={vehicle?.status || "ACTIVE"} />
      <Field label="Tài xế mặc định" name="default_driver_id" options={options} defaultValue={vehicle?.default_driver_id ?? ""} required={assigned} />
    </ActionDialog>
  );
}

export default function VehiclesPage() {
  const vehicles = useResource("/vehicles");
  const drivers = useResource("/drivers");
  const [form, setForm] = useState(null);
  const [removing, setRemoving] = useState(null);
  const [notice, setNotice] = useState("");

  function complete(message) {
    setForm(null);
    setRemoving(null);
    vehicles.reload();
    setNotice(message);
  }

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Quản lý phương tiện</h1>
        <button type="button" className={primary} disabled={!drivers.data} onClick={() => setForm({})}>Thêm phương tiện</button>
      </div>
      {notice && <p className="text-emerald-300" role="status">{notice}</p>}
      <ListStatus resource={vehicles} label="phương tiện" />
      {(drivers.error || !drivers.data) && <ListStatus resource={drivers} label="tài xế" />}
      <ul className="grid gap-3 xl:grid-cols-2">
        {vehicles.data?.map((vehicle) => (
          <li key={vehicle.id} className={`${card} space-y-2`}>
            <h2 className="font-semibold">{vehicle.license_plate}</h2>
            <p>{vehicle.model} · {vehicle.vehicle_type}</p>
            <p className="text-sm text-muted">{statuses[vehicle.status] || vehicle.status}</p>
            <p className="text-sm">Tài xế mặc định <strong>{vehicle.default_driver_name || "Chưa gán"}</strong></p>
            <div className="flex flex-wrap gap-2">
              <button type="button" className={button} disabled={!drivers.data} onClick={() => setForm({ vehicle })}>Sửa xe</button>
              <button type="button" className={button + " text-red-300"} onClick={() => setRemoving(vehicle)}>Xóa xe</button>
            </div>
          </li>
        ))}
      </ul>
      {form && <VehicleForm vehicle={form.vehicle} drivers={drivers.data} onClose={() => setForm(null)} onSaved={() => complete(form.vehicle ? "Đã cập nhật phương tiện." : "Đã thêm phương tiện.")} />}
      {removing && <ActionDialog title="Xóa phương tiện" action="Xác nhận xóa" onClose={() => setRemoving(null)} onSaved={() => complete("Đã xóa phương tiện.")}
        onSubmit={async () => {
          try {
            await api.delete(`/vehicles/${removing.id}`);
          } catch (error) {
            if (error.response?.status === 409) return "Không thể xóa xe đang có lịch chạy hoặc sắp chạy.";
            throw error;
          }
        }}>
        <p>Bạn muốn xóa xe <strong>{removing.license_plate}</strong>?</p>
      </ActionDialog>}
    </section>
  );
}
