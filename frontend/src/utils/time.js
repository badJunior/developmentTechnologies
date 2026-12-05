export function formatTime(value) {
  return new Date(value).toLocaleTimeString('ru-RU', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function formatInterval(interval) {
  return `${formatTime(interval.starts_at)}–${formatTime(interval.ends_at)}`;
}

export function isoToMinutes(value) {
  const date = new Date(value);
  return date.getHours() * 60 + date.getMinutes();
}

export function hhmmToMinutes(value) {
  const [hours, minutes] = value.split(':').map(Number);
  return hours * 60 + minutes;
}

export function minutesToHhmm(value) {
  const hours = String(Math.floor(value / 60)).padStart(2, '0');
  const minutes = String(value % 60).padStart(2, '0');
  return `${hours}:${minutes}`;
}

export function seatWorkingHours(kind) {
  return kind === 'meeting_room'
    ? { opensAt: 9 * 60, closesAt: 20 * 60 }
    : { opensAt: 8 * 60, closesAt: 22 * 60 };
}
