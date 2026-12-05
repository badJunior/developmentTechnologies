import { computed, ref } from 'vue';
import { defineStore } from 'pinia';
import { request } from '@/api/client.js';

const ACCESS_KEY = 'booking.access_token';
const REFRESH_KEY = 'booking.refresh_token';
const USER_KEY = 'booking.user';

function read(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function readUser() {
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export const useAuthStore = defineStore('auth', () => {
  const access = ref(read(ACCESS_KEY));
  const refreshToken = ref(read(REFRESH_KEY));
  const user = ref(readUser());
  const isAuthenticated = computed(() => Boolean(access.value));

  function persist() {
    try {
      if (access.value) localStorage.setItem(ACCESS_KEY, access.value);
      else localStorage.removeItem(ACCESS_KEY);

      if (refreshToken.value) localStorage.setItem(REFRESH_KEY, refreshToken.value);
      else localStorage.removeItem(REFRESH_KEY);

      if (user.value) localStorage.setItem(USER_KEY, JSON.stringify(user.value));
      else localStorage.removeItem(USER_KEY);
    } catch {
      // localStorage может быть недоступен, сессия останется только в памяти
    }
  }

  function applySession(session) {
    access.value = session.access_token;
    refreshToken.value = session.refresh_token;
    user.value = session.user;
    persist();
  }

  async function login(email, password) {
    const session = await request('/v1/auth/token', {
      method: 'POST',
      body: { email, password },
      auth: false,
      schema: 'AuthResponse',
    });
    applySession(session);
  }

  async function register(name, email, password) {
    const session = await request('/v1/auth/register', {
      method: 'POST',
      body: { name, email, password },
      auth: false,
      schema: 'AuthResponse',
    });
    applySession(session);
  }

  async function accessToken() {
    return access.value;
  }

  async function refresh() {
    if (!refreshToken.value) throw new Error('Нет refresh-токена');
    const session = await request('/v1/auth/refresh', {
      method: 'POST',
      body: { refresh_token: refreshToken.value },
      auth: false,
      schema: 'AuthResponse',
    });
    applySession(session);
    return session;
  }

  function logout() {
    access.value = null;
    refreshToken.value = null;
    user.value = null;
    persist();
  }

  return {
    user,
    isAuthenticated,
    login,
    register,
    logout,
    accessToken,
    refresh,
  };
});
