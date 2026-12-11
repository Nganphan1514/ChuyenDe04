import { card, DriverPage, ResourceStatus, ScheduleDetails, timestamp, useDriverResource } from "./driverShared";

export default function DriverSchedulesPage() {
  const schedules = useDriverResource("/schedules/me");
  const trips = [...(schedules.data || [])].sort((first, second) => timestamp(second.start_time) - timestamp(first.start_time));
  return (
    <DriverPage title="Lịch chạy">
      <ResourceStatus resource={schedules} label="lịch chạy" />
      {schedules.data?.length === 0 && <p className={card}>Bạn chưa có lịch chạy.</p>}
      <ul className="grid gap-3 sm:grid-cols-2">
        {trips.map((trip) => <li key={trip.id} className={card}><ScheduleDetails trip={trip} /></li>)}
      </ul>
    </DriverPage>
  );
}
