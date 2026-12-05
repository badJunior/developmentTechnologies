<script setup>
import { computed, ref } from 'vue';
import { createBooking } from '@/api/bookings.js';
import {
  formatInterval,
  hhmmToMinutes,
  isoToMinutes,
  minutesToHhmm,
  seatWorkingHours,
} from '@/utils/time.js';

const props = defineProps({
  seat: { type: Object, required: true },
  date: { type: String, required: true },
});
const emit = defineEmits(['created', 'cancelled']);

const hours = seatWorkingHours(props.seat.kind);
const busyIntervals = computed(() =>
  [...(props.seat.busy_intervals ?? [])].sort(
    (left, right) => new Date(left.starts_at) - new Date(right.starts_at),
  ),
);
const busyRanges = computed(() =>
  busyIntervals.value.map((interval) => [
    isoToMinutes(interval.starts_at),
    isoToMinutes(interval.ends_at),
  ]),
);

function findFirstFreeSlot() {
  for (const duration of [60, 30]) {
    for (let start = hours.opensAt; start + duration <= hours.closesAt; start += 30) {
      const end = start + duration;
      const isFree = busyRanges.value.every(
        ([busyStart, busyEnd]) => end <= busyStart || start >= busyEnd,
      );
      if (isFree) return { start, end };
    }
  }
  return {
    start: hours.opensAt,
    end: Math.min(hours.opensAt + 60, hours.closesAt),
  };
}

const initial = findFirstFreeSlot();
const startsAt = ref(minutesToHhmm(initial.start));
const endsAt = ref(minutesToHhmm(initial.end));
const isSubmitting = ref(false);
const error = ref(null);

const workingHoursLabel = computed(
  () => `${minutesToHhmm(hours.opensAt)}–${minutesToHhmm(hours.closesAt)}`,
);

function toLocalIso(date, time) {
  const local = new Date(`${date}T${time}:00`);
  if (Number.isNaN(local.getTime())) {
    throw new Error('Некорректная дата или время');
  }
  const pad = (value) => String(Math.abs(value)).padStart(2, '0');
  const offsetMinutes = -local.getTimezoneOffset();
  const sign = offsetMinutes >= 0 ? '+' : '-';
  const offsetHours = pad(Math.trunc(Math.abs(offsetMinutes) / 60));
  const offsetRest = pad(Math.abs(offsetMinutes) % 60);
  return `${date}T${time}:00${sign}${offsetHours}:${offsetRest}`;
}

function overlapsBusy(start, end) {
  return busyRanges.value.some(([busyStart, busyEnd]) => start < busyEnd && busyStart < end);
}

async function submit() {
  if (isSubmitting.value) return;
  error.value = null;

  const start = hhmmToMinutes(startsAt.value);
  const end = hhmmToMinutes(endsAt.value);

  if (end <= start) {
    error.value = 'Время окончания должно быть позже времени начала';
    return;
  }
  if (start < hours.opensAt || end > hours.closesAt) {
    error.value = `Бронировать можно с ${workingHoursLabel.value}`;
    return;
  }
  if (overlapsBusy(start, end)) {
    error.value = 'Это время уже занято. Выберите другой интервал.';
    return;
  }

  isSubmitting.value = true;
  try {
    const starts = toLocalIso(props.date, startsAt.value);
    const ends = toLocalIso(props.date, endsAt.value);

    await createBooking({ seatId: props.seat.id, startsAt: starts, endsAt: ends });
    emit('created');
  } catch (requestError) {
    error.value = requestError.userMessage ?? requestError.message ?? 'Не удалось создать бронь';
  } finally {
    isSubmitting.value = false;
  }
}
</script>

<template>
  <div class="modal-overlay">
    <div class="booking-form" role="dialog" aria-modal="true" aria-labelledby="booking-title">
      <h4 id="booking-title">Бронирование: {{ seat.code }}</h4>
      <p class="booking-date">{{ date }}</p>

      <div v-if="busyIntervals.length" class="busy-box">
        <p class="busy-label">Уже занято:</p>
        <ul>
          <li v-for="(interval, index) in busyIntervals" :key="index">
            {{ formatInterval(interval) }}
          </li>
        </ul>
      </div>

      <div class="form-group">
        <label for="booking-starts">Начало</label>
        <input id="booking-starts" v-model="startsAt" type="time" />
      </div>

      <div class="form-group">
        <label for="booking-ends">Окончание</label>
        <input id="booking-ends" v-model="endsAt" type="time" />
      </div>

      <p class="working-hours">Рабочие часы: {{ workingHoursLabel }}</p>
      <p v-if="error" class="error" role="alert">{{ error }}</p>

      <div class="actions">
        <button class="confirm-btn" type="button" :disabled="isSubmitting" @click="submit">
          {{ isSubmitting ? 'Отправка...' : 'Подтвердить' }}
        </button>
        <button class="cancel-btn" type="button" @click="$emit('cancelled')">Отмена</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 100;
}

.booking-form {
  background: white;
  padding: 30px;
  border-radius: 12px;
  width: 320px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
}

.booking-form h4 {
  margin-top: 0;
  margin-bottom: 4px;
  color: #2c3e50;
  text-align: center;
}

.booking-date {
  margin: 0 0 20px;
  text-align: center;
  color: #7f8c8d;
  font-size: 0.9rem;
}

.busy-box {
  background: #fdf2f2;
  border: 1px solid #f5c6c6;
  border-radius: 8px;
  padding: 10px 12px;
  margin-bottom: 16px;
}

.busy-box .busy-label {
  margin: 0 0 6px;
  color: #c0392b;
  font-size: 0.85rem;
  font-weight: 600;
}

.busy-box ul {
  margin: 0;
  padding-left: 18px;
  color: #c0392b;
  font-size: 0.9rem;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: bold;
  color: #555;
}

.form-group input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  box-sizing: border-box;
}

.working-hours {
  margin: 0 0 16px;
  color: #95a5a6;
  font-size: 0.85rem;
  text-align: center;
}

.error {
  color: #e74c3c;
  font-size: 0.9rem;
  margin-bottom: 16px;
  text-align: center;
}

.actions {
  display: flex;
  gap: 10px;
}

.actions button {
  flex: 1;
}

.cancel-btn {
  background-color: #95a5a6;
}

.cancel-btn:hover {
  background-color: #7f8c8d;
}
</style>
