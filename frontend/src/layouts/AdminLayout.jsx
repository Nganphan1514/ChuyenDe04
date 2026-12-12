import {
  BellRing, CalendarDays, Camera, LayoutDashboard, Megaphone, Shield, Siren, Truck, UsersRound,
} from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";
import LogoutButton from "../components/LogoutButton";

const sections = [
  {
    label: "Giám sát",
    links: [
      { to: "/admin/dashboard", label: "Tổng quan", icon: LayoutDashboard, end: true },
      { to: "/admin/alerts", label: "Cảnh báo", icon: BellRing },
      { to: "/admin/devices", label: "Thiết bị", icon: Camera },
    ],
  },
  {
    label: "Quản lý",
    links: [
      { to: "/admin/drivers", label: "Tài xế", icon: UsersRound },
      { to: "/admin/vehicles", label: "Phương tiện", icon: Truck },
      { to: "/admin/schedules", label: "Lịch chạy", icon: CalendarDays },
      { to: "/admin/incidents", label: "Sự cố", icon: Siren },
      { to: "/admin/notifications", label: "Thông báo", icon: Megaphone },
    ],
  },
];

export default function AdminLayout() {
  return (
    <div className="admin-shell">
      <a className="skip-link" href="#admin-content">Đến nội dung</a>
      <aside className="admin-sidebar">
        <Link className="portal-brand" to="/admin/dashboard" aria-label="SleepAlert, tổng quan quản lý">
          <span className="brand-icon"><Shield size={21} aria-hidden="true" /></span>
          <span><strong>SleepAlert</strong><small>Quản lý đội xe</small></span>
        </Link>
        <nav className="admin-nav" aria-label="Điều hướng quản lý">
          {sections.map(({ label, links }) => (
            <div className="admin-nav-group" key={label}>
              <p>{label}</p>
              <ul>
                {links.map(({ to, label: linkLabel, icon: Icon, end }) => (
                  <li key={to}>
                    <NavLink to={to} end={end}>
                      <Icon size={18} aria-hidden="true" />
                      <span>{linkLabel}</span>
                    </NavLink>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </nav>
        <LogoutButton />
      </aside>
      <main className="admin-content" id="admin-content" tabIndex={-1}>
        <Outlet />
      </main>
    </div>
  );
}
