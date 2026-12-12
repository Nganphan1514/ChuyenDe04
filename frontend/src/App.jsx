import { Link, Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute";
import AdminLayout from "./layouts/AdminLayout";
import DriverLayout from "./layouts/DriverLayout";
import AlertsPage from "./pages/admin/AlertsPage";
import DashboardPage from "./pages/admin/DashboardPage";
import DevicesPage from "./pages/admin/DevicesPage";
import DriversPage from "./pages/admin/DriversPage";
import IncidentsPage from "./pages/admin/IncidentsPage";
import NotificationsPage from "./pages/admin/NotificationsPage";
import SchedulesPage from "./pages/admin/SchedulesPage";
import VehiclesPage from "./pages/admin/VehiclesPage";
import DriverAlertsPage from "./pages/driver/DriverAlertsPage";
import DriverHomePage from "./pages/driver/DriverHomePage";
import DriverIncidentsPage from "./pages/driver/DriverIncidentsPage";
import DriverProfilePage from "./pages/driver/DriverProfilePage";
import DriverSchedulesPage from "./pages/driver/DriverSchedulesPage";
import LoginPage from "./pages/LoginPage";

function SectionStatus({ title, message }) {
  return (
    <section className="rounded-2xl border border-line bg-card p-5 sm:p-8">
      <h1 className="text-2xl font-bold text-ink sm:text-3xl">{title}</h1>
      <p className="mt-2 text-sm leading-relaxed text-muted sm:text-base">{message}</p>
    </section>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute role="ADMIN" />}>
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<Navigate to="dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="alerts" element={<AlertsPage />} />
          <Route path="devices" element={<DevicesPage />} />
          <Route path="drivers" element={<DriversPage />} />
          <Route path="vehicles" element={<VehiclesPage />} />
          <Route path="schedules" element={<SchedulesPage />} />
          <Route path="incidents" element={<IncidentsPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
        </Route>
      </Route>
      <Route element={<ProtectedRoute role="DRIVER" />}>
        <Route path="/driver" element={<DriverLayout />}>
          <Route index element={<Navigate to="home" replace />} />
          <Route path="home" element={<DriverHomePage />} />
          <Route path="schedules" element={<DriverSchedulesPage />} />
          <Route path="alerts" element={<DriverAlertsPage />} />
          <Route path="incidents" element={<DriverIncidentsPage />} />
          <Route path="profile" element={<DriverProfilePage />} />
        </Route>
      </Route>
      <Route
        path="*"
        element={
          <main className="mx-auto max-w-xl p-6">
            <SectionStatus title="Không tìm thấy trang" message="Đường dẫn này chưa có trong SleepAlert." />
            <Link className="portal-switch mt-4 inline-flex" to="/">Về trang chủ</Link>
          </main>
        }
      />
    </Routes>
  );
}
