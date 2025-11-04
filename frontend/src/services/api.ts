import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

// Create axios instance
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    const originalRequest = error.config
    
    // Handle 401 errors (token expired)
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      const authStore = useAuthStore()
      const refreshed = await authStore.refreshAccessToken()
      
      if (refreshed) {
        // Retry the original request with new token
        const token = localStorage.getItem('access_token')
        originalRequest.headers.Authorization = `Bearer ${token}`
        return api(originalRequest)
      } else {
        // Refresh failed, redirect to login
        authStore.logout()
        return Promise.reject(error)
      }
    }
    
    return Promise.reject(error)
  }
)

export default api

// API service functions
export const authAPI = {
  login: (credentials: { email: string; password: string }) =>
    api.post('/auth/login/', credentials),
  
  register: (data: { email: string; password: string; first_name: string; last_name: string }) =>
    api.post('/auth/register/', data),
  
  logout: (refreshToken: string) =>
    api.post('/auth/logout/', { refresh: refreshToken }),
  
  refreshToken: (refreshToken: string) =>
    api.post('/auth/token/refresh/', { refresh: refreshToken }),
  
  getProfile: () =>
    api.get('/auth/profile/'),
  
  updateProfile: (data: any) =>
    api.patch('/auth/profile/', data),
  
  changePassword: (data: { old_password: string; new_password: string }) =>
    api.post('/auth/change-password/', data),
}

export const productsAPI = {
  getProducts: (params?: any) =>
    api.get('/products/', { params }),
  
  getProduct: (id: number) =>
    api.get(`/products/${id}/`),
  
  getProductBySlug: (slug: string) =>
    api.get(`/products/slug/${slug}/`),
  
  getCategories: () =>
    api.get('/products/categories/'),
  
  searchProducts: (query: string, params?: any) =>
    api.get('/products/search/', { params: { q: query, ...params } }),
  
  getProductReviews: (productId: number, params?: any) =>
    api.get(`/products/${productId}/reviews/`, { params }),
  
  createReview: (productId: number, data: any) =>
    api.post(`/products/${productId}/reviews/`, data),
}

export const cartAPI = {
  getCart: () =>
    api.get('/cart/'),
  
  addToCart: (data: { product_id: number; quantity: number }) =>
    api.post('/cart/add/', data),
  
  updateCartItem: (itemId: number, data: { quantity: number }) =>
    api.patch(`/cart/items/${itemId}/`, data),
  
  removeCartItem: (itemId: number) =>
    api.delete(`/cart/items/${itemId}/`),
  
  clearCart: () =>
    api.delete('/cart/clear/'),
  
  syncCart: (data: { items: any[] }) =>
    api.post('/cart/sync/', data),
}

export const ordersAPI = {
  getOrders: (params?: any) =>
    api.get('/orders/', { params }),
  
  getOrder: (id: number) =>
    api.get(`/orders/${id}/`),
  
  createOrder: (data: any) =>
    api.post('/orders/', data),
  
  cancelOrder: (id: number) =>
    api.post(`/orders/${id}/cancel/`),
}

export const paymentsAPI = {
  createPaymentIntent: (data: { amount: number; currency: string }) =>
    api.post('/payments/create-intent/', data),
  
  confirmPayment: (data: { payment_intent_id: string; order_id: number }) =>
    api.post('/payments/confirm/', data),
  
  getPaymentMethods: () =>
    api.get('/payments/methods/'),
}

export const wishlistAPI = {
  getWishlist: () =>
    api.get('/wishlist/'),
  
  addToWishlist: (productId: number) =>
    api.post('/wishlist/add/', { product_id: productId }),
  
  removeFromWishlist: (productId: number) =>
    api.delete(`/wishlist/remove/${productId}/`),
}
