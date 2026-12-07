import { Link, Navigate, Route, Routes } from "react-router-dom";
import AdminLayout from "./layouts/AdminLayout";
import DriverLayout from "./layouts/DriverLayout";
import AlertsPage from "./pages/admin/AlertsPage";
import DashboardPage from "./pages/admin/DashboardPage";
import DevicesPage from "./pages/admin/DevicesPage";

const adminSections = [
  { path: "drivers", title: "Tài xế" },
  { path: "vehicles", title: "Phương tiện" },
  { path: "schedules", title: "Lịch chạy" },
  { path: "incidents", title: "Sự cố" },
];

const driverSections = [
  { path: "schedules", title: "Lịch chạy" },
  { path: "alerts", title: "Cảnh báo" },
  { path: "incidents", title: "Sự cố" },
  { path: "profile", title: "Hồ sơ" },
];

function SectionStatus({ title, message }) {
  return (
    <section className="rounded-2xl border border-line bg-card p-5 sm:p-8">
      <h1 className="text-2xl font-bold text-ink sm:text-3xl">{title}</h1>
      <p className="mt-2 text-sm leading-relaxed text-muted sm:text-base">{message}</p>
    </section>
  );
}

// Existing Admin pages expect an access token before making API requests.
function AdminDataPage({ title, children }) {
  if (!localStorage.getItem("access_token")) {
    return <SectionStatus title={title} message="Cần phiên đăng nhập để tải dữ liệu quản lý." />;
  }
  return children;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/admin" replace />} />
      <Route path="/admin" element={<AdminLayout />}>
        <Route index element={<AdminDataPage title="Tổng quan đội xe"><DashboardPage /></AdminDataPage>} />
        <Route path="alerts" element={<AdminDataPage title="Cảnh báo"><AlertsPage /></AdminDataPage>} />
        <Route path="devices" element={<AdminDataPage title="Thiết bị"><DevicesPage /></AdminDataPage>} />
        {adminSections.map(({ path, title }) => (
          <Route key={path} path={path} element={<SectionStatus title={title} message="Tính năng chưa được kết nối." />} />
        ))}
      </Route>
      <Route path="/driver" element={<DriverLayout />}>
        <Route index element={<SectionStatus title="Trang chủ tài xế" message="Ca chạy và thông báo sẽ xuất hiện sau khi kết nối phiên tài xế." />} />
        {driverSections.map(({ path, title }) => (
          <Route key={path} path={path} element={<SectionStatus title={title} message="Tính năng chưa được kết nối." />} />
        ))}
      </Route>
      <Route
        path="*"
        element={
          <main className="mx-auto max-w-xl p-6">
            <SectionStatus title="Không tìm thấy trang" message="Đường dẫn này chưa có trong SleepAlert." />
            <Link className="portal-switch mt-4 inline-flex" to="/admin">Về tổng quan</Link>
          </main>
        }
      />
    </Routes>
  );
}
