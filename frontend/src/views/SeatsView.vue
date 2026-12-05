<script setup>
import { onMounted, ref } from 'vue';
import { fetchSeats } from '@/api/seats.js';
import SeatCard from '@/components/SeatCard.vue';
import BookingForm from '@/components/BookingForm.vue';

function todayIso() {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 10);
}

const seats = ref([]);
const error = ref(null);
const notice = ref(null);
const isLoading = ref(true);
const selectedSeat = ref(null);
const selectedDate = ref(todayIso());

async function loadSeats() {
  isLoading.value = true;
  error.value = null;
  try {
    seats.value = await fetchSeats(selectedDate.value);
  } catch (requestError) {
    error.value = requestError;
  } finally {
    isLoading.value = false;
  }
}

function onDateChange() {
  notice.value = null;
  selectedSeat.value = null;
  loadSeats();
}

function onBook(seat) {
  selectedSeat.value = seat;
}

async function onCreated() {
  selectedSeat.value = null;
  await loadSeats();
  notice.value = 'Бронирование создано. Доступность места обновлена.';
}

onMounted(loadSeats);
</script>

<template>
  <main>
    <div class="page-head">
      <div>
        <h1>Свободные места</h1>
        <p class="subtitle">Выберите дату и забронируйте стол или переговорную.</p>
      </div>
    </div>

    <div class="date-picker">
      <label for="seats-date">Выберите дату:</label>
      <input id="seats-date" v-model="selectedDate" type="date" @change="onDateChange" />
    </div>

    <p v-if="notice" class="notice" role="status">{{ notice }}</p>

    <div v-if="isLoading" class="state-msg">Загрузка...</div>
    <div v-else-if="error" class="state-msg error">
      {{ error.userMessage ?? error.message }}
    </div>
    <div v-else-if="seats.length === 0" class="state-msg">На эту дату свободных мест нет.</div>

    <div v-else class="seats-grid">
      <SeatCard
        v-for="seat in seats"
        :key="seat.id"
        :seat="seat"
        @book="onBook"
      />
    </div>

    <BookingForm
      v-if="selectedSeat"
      :seat="selectedSeat"
      :date="selectedDate"
      @created="onCreated"
      @cancelled="selectedSeat = null"
    />
  </main>
</template>

<style scoped>
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
}

.subtitle {
  margin: -12px 0 24px;
  color: #6b7c8f;
}

.date-picker {
  margin-bottom: 24px;
  font-size: 1.1rem;
}

.date-picker input {
  padding: 8px;
  font-size: 1rem;
  border: 1px solid #ccc;
  border-radius: 6px;
}

.notice {
  background: #e8f8f5;
  color: #1e8449;
  border: 1px solid #b9e6d3;
  border-radius: 8px;
  padding: 12px 14px;
  margin: 0 0 20px;
}

.state-msg {
  font-size: 1.2rem;
  color: #555;
  text-align: center;
  margin-top: 40px;
}

.state-msg.error {
  color: #e74c3c;
}

.seats-grid {
  display: flex;
  flex-wrap: wrap;
  margin: -10px;
}
</style>
