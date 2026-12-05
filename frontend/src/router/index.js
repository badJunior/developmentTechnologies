import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/stores/auth.js';
import AuthView from '@/views/AuthView.vue';
import SeatsView from '@/views/SeatsView.vue';

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/seats' },
    { path: '/login', component: AuthView },
    { path: '/seats', component: SeatsView, meta: { requiresAuth: true } },
  ],
});

router.beforeEach((to) => {
  const auth = useAuthStore();

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { path: '/login', query: { redirect: to.fullPath } };
  }

  if (to.path === '/login' && auth.isAuthenticated) {
    return { path: '/seats' };
  }

  return true;
});
