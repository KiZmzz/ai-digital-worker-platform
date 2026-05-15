import { createRouter, createWebHistory } from 'vue-router'
import AppShell from '../layouts/AppShell.vue'
import { useAuthStore } from '../stores/auth'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: () => import('../views/Login.vue') },
    {
      path: '/',
      component: AppShell,
      children: [
        { path: '', component: () => import('../views/Dashboard.vue') },
        { path: 'projects', component: () => import('../views/Projects.vue') },
        { path: 'requirements', component: () => import('../views/Requirements.vue') },
        { path: 'runs/:id', component: () => import('../views/RunDetail.vue') },
        { path: 'tasks', component: () => import('../views/Tasks.vue') },
        { path: 'knowledge', component: () => import('../views/Knowledge.vue') },
        { path: 'logs', component: () => import('../views/Logs.vue') },
        { path: 'settings', component: () => import('../views/Settings.vue') }
      ]
    }
  ]
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.path !== '/login' && !auth.isAuthenticated) {
    return '/login'
  }
  if (to.path === '/login' && auth.isAuthenticated) {
    return '/'
  }
  return true
})

