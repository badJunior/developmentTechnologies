<script setup>
import { computed } from 'vue';
import { RouterView, useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth.js';

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();

const showHeader = computed(() => auth.isAuthenticated && route.path !== '/login');

function logout() {
  auth.logout();
  router.push('/login');
}
</script>

<template>
  <header v-if="showHeader" class="app-header">
    <div class="app-brand">Бронирование мест</div>
    <div class="app-account">
      <span class="app-user">{{ auth.user?.name || auth.user?.email }}</span>
      <button class="logout-btn" type="button" @click="logout">Выйти</button>
    </div>
  </header>
  <RouterView />
</template>
