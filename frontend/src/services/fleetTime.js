const timeZone = "Asia/Ho_Chi_Minh";

const dateTime = new Intl.DateTimeFormat("vi-VN", { dateStyle: "short", timeStyle: "short", timeZone });

const formDateTime = new Intl.DateTimeFormat("sv-SE", {
  timeZone, year: "numeric", month: "2-digit", day: "2-digit",
  hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
});

export function timestamp(value) {
  if (!value) return NaN;
  return Date.parse(/(?:Z|[+-]\d{2}:?\d{2})$/i.test(value) ? value : value + "Z");
}

export function formatTime(value) {
  const time = timestamp(value);
  return Number.isFinite(time) ? dateTime.format(time) : "Chưa có thời gian";
}

export function toScheduleField(value) {
  const time = timestamp(value);
  return Number.isFinite(time) ? formDateTime.format(time).replace(" ", "T") : "";
}

export function fromScheduleField(value) {
  return value ? Date.parse(value + "+07:00") : NaN;
}
