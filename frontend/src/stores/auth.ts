import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { api } from '../api/client'
import type { AuthResponse, Organization, User } from '../api/types'

const TOKEN_KEY = 'ai-workers-token'
const ORG_KEY = 'ai-workers-org'
const USER_KEY = 'ai-workers-user'
const ORGS_KEY = 'ai-workers-orgs'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) || '')
  const activeOrganizationId = ref(localStorage.getItem(ORG_KEY) || '')
  const user = ref<User | null>(JSON.parse(localStorage.getItem(USER_KEY) || 'null'))
  const organizations = ref<Organization[]>(JSON.parse(localStorage.getItem(ORGS_KEY) || '[]'))
  const isAuthenticated = computed(() => Boolean(token.value))

  function persist(payload: AuthResponse) {
    token.value = payload.access_token
    user.value = payload.user
    organizations.value = payload.organizations
    activeOrganizationId.value = payload.active_organization_id
    localStorage.setItem(TOKEN_KEY, token.value)
    localStorage.setItem(ORG_KEY, activeOrganizationId.value)
    localStorage.setItem(USER_KEY, JSON.stringify(user.value))
    localStorage.setItem(ORGS_KEY, JSON.stringify(organizations.value))
  }

  async function login(email: string, password: string) {
    const { data } = await api.post<AuthResponse>('/auth/login', { email, password })
    persist(data)
  }

  async function register(fullName: string, email: string, password: string, organizationName: string) {
    const { data } = await api.post<AuthResponse>('/auth/register', {
      full_name: fullName,
      email,
      password,
      organization_name: organizationName
    })
    persist(data)
  }

  function switchOrganization(id: string) {
    activeOrganizationId.value = id
    localStorage.setItem(ORG_KEY, id)
  }

  function logout() {
    token.value = ''
    activeOrganizationId.value = ''
    user.value = null
    organizations.value = []
    localStorage.clear()
  }

  return {
    token,
    activeOrganizationId,
    user,
    organizations,
    isAuthenticated,
    login,
    register,
    switchOrganization,
    logout
  }
})

