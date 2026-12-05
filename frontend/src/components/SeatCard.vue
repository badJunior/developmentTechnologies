<script setup>
import { computed } from 'vue';
import { formatInterval } from '@/utils/time.js';

const props = defineProps({
  seat: { type: Object, required: true },
});
defineEmits(['book']);

const status = computed(() => {
  if (!props.seat.busy_intervals?.length) return 'free';
  return props.seat.is_fully_booked ? 'busy' : 'partial';
});

const busyIntervals = computed(() =>
  [...(props.seat.busy_intervals ?? [])].sort(
    (left, right) => new Date(left.starts_at) - new Date(right.starts_at),
  ),
);

const statusLabel = computed(
  () =>
    ({
      free: 'Свободно',
      partial: 'Частично занято',
      busy: 'Занято',
    })[status.value],
);
</script>

<template>
  <div
    class="seat-card"
    :class="{ 'is-busy': seat.is_fully_booked, 'is-partial': status === 'partial' }"
  >
    <div class="seat-header">
      <h3>{{ seat.code }}</h3>
      <span class="badge" :class="status">{{ statusLabel }}</span>
    </div>

    <div class="seat-details">
      <p>Тип: <strong>{{ seat.kind === 'desk' ? 'Стол' : 'Переговорная' }}</strong></p>
      <p>Вместимость: <strong>{{ seat.capacity }} чел.</strong></p>
    </div>

    <div v-if="busyIntervals.length" class="busy-details">
      <p class="busy-label">Занятые интервалы:</p>
      <ul class="busy-slots">
        <li v-for="(interval, index) in busyIntervals" :key="index">
          {{ formatInterval(interval) }}
        </li>
      </ul>
    </div>

    <button
      v-if="seat.is_available"
      class="book-btn"
      type="button"
      @click="$emit('book', seat)"
    >
      Забронировать
    </button>
  </div>
</template>

<style scoped>
.seat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  border: 1px solid #e0e0e0;
  display: inline-block;
  vertical-align: top;
  width: 240px;
  margin: 10px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.seat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.1);
}

.seat-card.is-busy {
  opacity: 0.85;
  background: #fafafa;
}

.seat-card.is-partial {
  border-color: #f0d9b5;
}

.seat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  border-bottom: 1px solid #eee;
  padding-bottom: 12px;
}

.seat-header h3 {
  margin: 0;
  color: #2c3e50;
}

.badge {
  font-size: 0.78rem;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: bold;
  white-space: nowrap;
}

.badge.free {
  background-color: #e8f8f5;
  color: #27ae60;
}

.badge.partial {
  background-color: #fef5e7;
  color: #b9770e;
}

.badge.busy {
  background-color: #fdedec;
  color: #e74c3c;
}

.seat-details p {
  margin: 8px 0;
  color: #555;
  font-size: 0.95rem;
}

.busy-details {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px dashed #e0e0e0;
}

.busy-label {
  margin: 0 0 6px;
  color: #95a5a6;
  font-size: 0.85rem;
}

.busy-slots {
  margin: 0;
  padding-left: 18px;
  color: #e74c3c;
  font-size: 0.9rem;
}

.book-btn {
  width: 100%;
  margin-top: 16px;
}
</style>
