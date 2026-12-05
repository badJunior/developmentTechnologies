import { useAuthStore } from '@/stores/auth.js';
import { ApiError } from './errors.js';
import { validateResponse } from './validate.js';

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api';

export async function request(
  path,
  { method = 'GET', body, schema, auth = true, retried = false } = {},
) {
  const authStore = useAuthStore();
  const headers = { Accept: 'application/json' };
  if (body) headers['Content-Type'] = 'application/json';
  if (auth) {
    const token = await authStore.accessToken();
    if (!token) throw new ApiError(401, { detail: 'Требуется авторизация' });
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (response.status === 401 && auth && !retried) {
    try {
      await authStore.refresh();
    } catch {
      authStore.logout();
      throw new ApiError(401, { detail: 'Сессия истекла, войдите снова' });
    }
    return request(path, { method, body, schema, auth, retried: true });
  }

  const payload = await response.json().catch(() => null);

  if (!response.ok) {
    throw new ApiError(response.status, payload ?? {});
  }

  return schema ? validateResponse(schema, payload) : payload;
}
