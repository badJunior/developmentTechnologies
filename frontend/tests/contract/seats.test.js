import { describe, expect, it } from 'vitest';
import { validateResponse } from '../../src/api/validate.js';

const seat = {
  id: '11111111-1111-1111-1111-111111111111',
  code: 'desk-1',
  kind: 'desk',
  capacity: 1,
  is_available: true,
  is_fully_booked: false,
  busy_intervals: [],
};

describe('SeatListResponse contract', () => {
  it('accepts an object with items', () => {
    expect(() => validateResponse('SeatListResponse', { items: [seat] })).not.toThrow();
  });

  it('rejects a bare array (contract regression)', () => {
    expect(() => validateResponse('SeatListResponse', [seat])).toThrow();
  });
});
