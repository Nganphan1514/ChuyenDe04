import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { useState } from "react";
import { api, changePassword } from "../../services/api";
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

function ChangePasswordForm() {
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState(null);

  async function submit(event) {
    event.preventDefault();
    if (submitting) return;
    setFeedback(null);
    setSubmitting(true);
    try {
      await changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword("");
      setNewPassword("");
      setFeedback({ type: "ok", text: "Đổi mật khẩu thành công. Các phiên đăng nhập cũ đã bị thu hồi." });
    } catch (err) {
      setFeedback({
        type: "err",
        text: err.response?.data?.detail || "Không thể đổi mật khẩu. Kiểm tra lại mật khẩu hiện tại.",
      });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className={`${card} space-y-4`} onSubmit={submit}>
      <h2 className="text-lg font-semibold">Đổi mật khẩu</h2>
      <label className="block text-sm">
        Mật khẩu hiện tại
        <input className={field} type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} required minLength={4} disabled={submitting} />
      </label>
      <label className="block text-sm">
        Mật khẩu mới (tối thiểu 8 ký tự)
        <input className={field} type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required minLength={8} disabled={submitting} />
      </label>
      {feedback && (
        <p className={`text-sm ${feedback.type === "ok" ? "text-emerald-300" : "text-red-300"}`} role="status">
          {feedback.text}
        </p>
      )}
      <button className={primaryButton} type="submit" disabled={submitting}>
        {submitting ? "Đang cập nhật…" : "Cập nhật mật khẩu"}
      </button>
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
          <ChangePasswordForm />
        </>
      )}
    </DriverPage>
  );
}
