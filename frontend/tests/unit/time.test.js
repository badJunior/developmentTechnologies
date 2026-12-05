import { describe, expect, it } from 'vitest';
import {
  formatInterval,
  hhmmToMinutes,
  isoToMinutes,
  minutesToHhmm,
  seatWorkingHours,
} from '../../src/utils/time.js';

describe('time utilities', () => {
  it('converts HH:MM to minutes and back', () => {
    expect(hhmmToMinutes('09:30')).toBe(570);
    expect(minutesToHhmm(570)).toBe('09:30');
    expect(minutesToHhmm(0)).toBe('00:00');
    expect(minutesToHhmm(23 * 60 + 59)).toBe('23:59');
  });

  it('returns working hours per seat kind', () => {
    expect(seatWorkingHours('desk')).toEqual({ opensAt: 8 * 60, closesAt: 22 * 60 });
    expect(seatWorkingHours('meeting_room')).toEqual({
      opensAt: 9 * 60,
      closesAt: 20 * 60,
    });
  });

  it('converts an ISO datetime to local minutes', () => {
    const date = new Date(2026, 11, 21, 15, 45);
    expect(isoToMinutes(date.toISOString())).toBe(15 * 60 + 45);
  });

  it('formats an interval without seconds', () => {
    const start = new Date(2026, 11, 21, 9, 0).toISOString();
    const end = new Date(2026, 11, 21, 12, 30).toISOString();
    expect(formatInterval({ starts_at: start, ends_at: end })).toBe('09:00–12:30');
  });
});
