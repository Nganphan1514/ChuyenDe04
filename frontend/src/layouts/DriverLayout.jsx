import { Bell, CalendarDays, House, Shield, Siren, UserRound } from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";
import LogoutButton from "../components/LogoutButton";

const links = [
  { to: "/driver/home", label: "Trang chủ", icon: House, end: true },
  { to: "/driver/schedules", label: "Lịch chạy", icon: CalendarDays },
  { to: "/driver/alerts", label: "Cảnh báo", icon: Bell },
  { to: "/driver/incidents", label: "Sự cố", icon: Siren },
  { to: "/driver/profile", label: "Hồ sơ", icon: UserRound },
];

export default function DriverLayout() {
  return (
    <div className="driver-shell">
      <a className="skip-link" href="#driver-content">Đến nội dung</a>
      <header className="driver-header">
        <Link className="portal-brand" to="/driver/home" aria-label="SleepAlert, trang chủ tài xế">
          <span className="brand-icon"><Shield size={21} aria-hidden="true" /></span>
          <span><strong>SleepAlert</strong><small>Cổng tài xế</small></span>
        </Link>
        <LogoutButton />
      </header>
      <main className="driver-content" id="driver-content" tabIndex={-1}>
        <Outlet />
      </main>
      <nav className="driver-nav" aria-label="Điều hướng tài xế">
        <ul>
          {links.map(({ to, label, icon: Icon, end }) => (
            <li key={to}>
              <NavLink to={to} end={end}>
                <Icon size={20} aria-hidden="true" />
                <span>{label}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );
}
