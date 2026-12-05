import { request } from './client.js';

export async function fetchSeats(date) {
  const response = await request(`/v1/seats?date=${encodeURIComponent(date)}`, {
    auth: false,
    schema: 'SeatListResponse',
  });
  return response.items;
}
