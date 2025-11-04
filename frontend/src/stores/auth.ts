import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import api from '@/services/api'

export interface User {
  id: number
  email: string
  first_name: string
  last_name: string
  is_staff: boolean
  date_joined: string
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  password_confirm: string
  first_name: string
  last_name: string
}

export const useAuthStore = defineStore('auth', () => {
  const router = useRouter()
  const toast = useToast()
  
  // State
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(null)
  const refreshToken = ref<string | null>(null)
  const loading = ref(false)
  
  // Getters
  const isAuthenticated = computed(() => !!accessToken.value && !!user.value)
  const isStaff = computed(() => user.value?.is_staff || false)
  const fullName = computed(() => {
    if (!user.value) return ''
    return `${user.value.first_name} ${user.value.last_name}`.trim()
  })
  
  // Actions
  const initializeAuth = () => {
    const storedToken = localStorage.getItem('access_token')
    const storedRefreshToken = localStorage.getItem('refresh_token')
    const storedUser = localStorage.getItem('user')
    
    if (storedToken && storedRefreshToken && storedUser) {
      accessToken.value = storedToken
      refreshToken.value = storedRefreshToken
      user.value = JSON.parse(storedUser)
      
      // Set default authorization header
      api.defaults.headers.common['Authorization'] = `Bearer ${storedToken}`
    }
  }
  
  const login = async (credentials: LoginCredentials) => {
    loading.value = true
    try {
      const response = await api.post('/auth/login/', credentials)
      const { access, refresh, user: userData } = response.data
      
      // Store tokens and user data
      accessToken.value = access
      refreshToken.value = refresh
      user.value = userData
      
      // Persist to localStorage
      localStorage.setItem('access_token', access)
      localStorage.setItem('refresh_token', refresh)
      localStorage.setItem('user', JSON.stringify(userData))
      
      // Set default authorization header
      api.defaults.headers.common['Authorization'] = `Bearer ${access}`
      
      toast.success('Login successful!')
      
      // Redirect to intended page or home
      const redirect = router.currentRoute.value.query.redirect as string
      router.push(redirect || '/')
      
      return { success: true }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Login failed'
      toast.error(message)
      return { success: false, error: message }
    } finally {
      loading.value = false
    }
  }
  
  const register = async (data: RegisterData) => {
    loading.value = true
    try {
      const response = await api.post('/auth/register/', data)
      toast.success('Registration successful! Please log in.')
      router.push('/login')
      return { success: true }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Registration failed'
      toast.error(message)
      return { success: false, error: message }
    } finally {
      loading.value = false
    }
  }
  
  const logout = async () => {
    try {
      if (refreshToken.value) {
        await api.post('/auth/logout/', { refresh: refreshToken.value })
      }
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      // Clear state
      user.value = null
      accessToken.value = null
      refreshToken.value = null
      
      // Clear localStorage
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user')
      
      // Remove authorization header
      delete api.defaults.headers.common['Authorization']
      
      toast.success('Logged out successfully')
      router.push('/')
    }
  }
  
  const refreshAccessToken = async () => {
    if (!refreshToken.value) {
      logout()
      return false
    }
    
    try {
      const response = await api.post('/auth/token/refresh/', {
        refresh: refreshToken.value
      })
      
      const { access } = response.data
      accessToken.value = access
      localStorage.setItem('access_token', access)
      api.defaults.headers.common['Authorization'] = `Bearer ${access}`
      
      return true
    } catch (error) {
      logout()
      return false
    }
  }
  
  const updateProfile = async (profileData: Partial<User>) => {
    loading.value = true
    try {
      const response = await api.patch('/auth/profile/', profileData)
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
      toast.success('Profile updated successfully!')
      return { success: true }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Profile update failed'
      toast.error(message)
      return { success: false, error: message }
    } finally {
      loading.value = false
    }
  }
  
  return {
    // State
    user,
    loading,
    
    // Getters
    isAuthenticated,
    isStaff,
    fullName,
    
    // Actions
    initializeAuth,
    login,
    register,
    logout,
    refreshAccessToken,
    updateProfile,
  }
})
