<script setup>
import { computed, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth.js';

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();

const mode = ref('login');
const name = ref('');
const email = ref('');
const password = ref('');
const error = ref(null);
const isSubmitting = ref(false);

const isRegister = computed(() => mode.value === 'register');
const title = computed(() => (isRegister.value ? 'Регистрация' : 'Вход'));
const submitLabel = computed(() => {
  if (isSubmitting.value) return 'Подождите...';
  return isRegister.value ? 'Создать аккаунт' : 'Войти';
});

function setMode(nextMode) {
  mode.value = nextMode;
  error.value = null;
  password.value = '';
}

async function submit() {
  if (isSubmitting.value) return;
  error.value = null;

  const trimmedName = name.value.trim();
  if (isRegister.value && trimmedName.length === 0) {
    error.value = 'Укажите имя';
    return;
  }
  if (isRegister.value && password.value.length < 8) {
    error.value = 'Пароль должен содержать не менее 8 символов';
    return;
  }

  isSubmitting.value = true;
  try {
    if (isRegister.value) {
      await auth.register(trimmedName, email.value, password.value);
    } else {
      await auth.login(email.value, password.value);
    }
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/seats';
    await router.push(redirect);
  } catch (requestError) {
    error.value = requestError.userMessage ?? requestError.message ?? 'Не удалось выполнить запрос';
  } finally {
    isSubmitting.value = false;
  }
}
</script>

<template>
  <main class="auth-page">
    <section class="auth-card">
      <div class="auth-logo">Бронирование мест</div>
      <h1>{{ title }}</h1>
      <p class="auth-subtitle">
        {{ isRegister ? 'Создайте аккаунт, чтобы бронировать столы и переговорные' : 'Войдите, чтобы продолжить' }}
      </p>

      <div class="auth-tabs" role="tablist" aria-label="Режим авторизации">
        <button
          type="button"
          role="tab"
          :aria-selected="!isRegister"
          :class="{ active: !isRegister }"
          @click="setMode('login')"
        >
          Вход
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="isRegister"
          :class="{ active: isRegister }"
          @click="setMode('register')"
        >
          Регистрация
        </button>
      </div>

      <form class="auth-form" @submit.prevent="submit">
        <div v-if="isRegister" class="form-group">
          <label for="auth-name">Имя</label>
          <input
            id="auth-name"
            v-model="name"
            type="text"
            autocomplete="name"
            placeholder="Как к вам обращаться"
            required
          />
        </div>

        <div class="form-group">
          <label for="auth-email">Email</label>
          <input
            id="auth-email"
            v-model="email"
            type="email"
            autocomplete="email"
            placeholder="you@example.com"
            required
          />
        </div>

        <div class="form-group">
          <label for="auth-password">Пароль</label>
          <input
            id="auth-password"
            v-model="password"
            type="password"
            :autocomplete="isRegister ? 'new-password' : 'current-password'"
            :placeholder="isRegister ? 'Не менее 8 символов' : 'Введите пароль'"
            required
          />
        </div>

        <p v-if="error" class="auth-error" role="alert">{{ error }}</p>

        <button class="auth-submit" type="submit" :disabled="isSubmitting">
          {{ submitLabel }}
        </button>
      </form>
    </section>
  </main>
</template>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
}

.auth-card {
  width: 100%;
  max-width: 400px;
  background: #fff;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 18px 45px rgba(44, 62, 80, 0.12);
}

.auth-logo {
  font-size: 0.85rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #3498db;
  margin-bottom: 12px;
}

h1 {
  margin: 0 0 8px;
  font-size: 1.8rem;
}

.auth-subtitle {
  margin: 0 0 24px;
  color: #6b7c8f;
  line-height: 1.45;
}

.auth-tabs {
  display: flex;
  gap: 8px;
  background: #f0f4f7;
  border-radius: 10px;
  padding: 4px;
  margin-bottom: 24px;
}

.auth-tabs button {
  flex: 1;
  background: transparent;
  color: #47617a;
  padding: 10px;
  border-radius: 8px;
  font-weight: 600;
}

.auth-tabs button:hover {
  background: rgba(52, 152, 219, 0.1);
}

.auth-tabs button.active {
  background: #fff;
  color: #2c3e50;
  box-shadow: 0 2px 6px rgba(44, 62, 80, 0.12);
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: 600;
  color: #47617a;
}

.form-group input {
  width: 100%;
  padding: 11px 12px;
  border: 1px solid #cfd9e2;
  border-radius: 8px;
  font-size: 1rem;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: 2px solid rgba(52, 152, 219, 0.35);
  border-color: #3498db;
}

.auth-error {
  color: #e74c3c;
  background: #fdedec;
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 0.92rem;
  margin: 0 0 16px;
}

.auth-submit {
  width: 100%;
  padding: 12px;
  font-weight: 600;
}
</style>
