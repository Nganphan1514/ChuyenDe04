import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { api } from "../../services/api";
import { card, DriverPage, field, primaryButton } from "./driverShared";

function ProfileForm({ profile, onSave }) {
  const [phone, setPhone] = useState(profile.phone || "");
  const [address, setAddress] = useState(profile.address || "");
  const [submitting, setSubmitting] = useState(false);
  const [status, setStatus] = useState(null);

  async function save(event) {
    event.preventDefault();
    if (submitting) return;
    setStatus(null);
    setSubmitting(true);
    try {
      const { data } = await api.put("/drivers/me", { phone: phone.trim(), address: address.trim() });
      setPhone(data.phone || "");
      setAddress(data.address || "");
      onSave(data);
      setStatus("saved");
    } catch {
      setStatus("error");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className={`${card} space-y-4`} onSubmit={save}>
      <h2 className="text-lg font-semibold">Thông tin liên hệ</h2>
      <label className="block text-sm">
        Số điện thoại
        <input className={field} name="phone" type="tel" autoComplete="tel" maxLength={20} value={phone} onChange={(event) => setPhone(event.target.value)} disabled={submitting} />
      </label>
      <label className="block text-sm">
        Địa chỉ
        <textarea className={field} name="address" autoComplete="street-address" rows={3} maxLength={255} value={address} onChange={(event) => setAddress(event.target.value)} disabled={submitting} />
      </label>
      {status === "error" && <p className="text-sm text-red-300" role="alert">Không thể lưu hồ sơ. Hãy thử lại.</p>}
      {status === "saved" && <p className="text-sm text-emerald-300" role="status">Đã lưu thông tin liên hệ.</p>}
      <button className={primaryButton} type="submit" disabled={submitting}>{submitting ? "Đang lưu…" : "Lưu thay đổi"}</button>
    </form>
  );
}

export default function DriverProfilePage() {
  const profile = useResource("/drivers/me");
  return (
    <DriverPage title="Hồ sơ tài xế">
      <ResourceStatus resource={profile} label="hồ sơ" />
      {profile.data && (
        <>
          <section className={card}>
            <h2 className="text-lg font-semibold">{profile.data.full_name}</h2>
            <p className="mt-1 text-sm text-muted">Tài khoản {profile.data.username}</p>
          </section>
          <ProfileForm profile={profile.data} onSave={(updated) => profile.setData(() => updated)} />
        </>
      )}
    </DriverPage>
  );
}
