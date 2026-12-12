import ResourceStatus from "../../components/ResourceStatus";
import { useResource } from "../../hooks/useResource";
import { card, DriverPage, ScheduleDetails, timestamp } from "./driverShared";

export default function DriverSchedulesPage() {
  const schedules = useResource("/schedules/me");
  const trips = [...(schedules.data || [])].sort((first, second) => timestamp(second.start_time) - timestamp(first.start_time));
  return (
    <DriverPage title="Lịch chạy">
      <ResourceStatus resource={schedules} label="lịch chạy" emptyMessage="Bạn chưa có lịch chạy." />
      <ul className="grid gap-3 sm:grid-cols-2">
        {trips.map((trip) => <li key={trip.id} className={card}><ScheduleDetails trip={trip} /></li>)}
      </ul>
    </DriverPage>
  );
}
