import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useToast } from 'vue-toastification'
import api from '@/services/api'
import { useAuthStore } from './auth'

export interface CartItem {
  id: number
  product: {
    id: number
    name: string
    price: string
    image: string
    slug: string
  }
  quantity: number
  created_at: string
}

export interface Cart {
  id: number
  items: CartItem[]
  total_items: number
  total_price: string
  created_at: string
  updated_at: string
}

export const useCartStore = defineStore('cart', () => {
  const toast = useToast()
  const authStore = useAuthStore()
  
  // State
  const cart = ref<Cart | null>(null)
  const loading = ref(false)
  
  // Getters
  const itemCount = computed(() => cart.value?.total_items || 0)
  const totalPrice = computed(() => cart.value?.total_price || '0.00')
  const items = computed(() => cart.value?.items || [])
  const isEmpty = computed(() => itemCount.value === 0)
  
  // Actions
  const fetchCart = async () => {
    if (!authStore.isAuthenticated) {
      // Load cart from localStorage for anonymous users
      const localCart = localStorage.getItem('cart')
      if (localCart) {
        cart.value = JSON.parse(localCart)
      }
      return
    }
    
    loading.value = true
    try {
      const response = await api.get('/cart/')
      cart.value = response.data
    } catch (error) {
      console.error('Failed to fetch cart:', error)
    } finally {
      loading.value = false
    }
  }
  
  const addToCart = async (productId: number, quantity: number = 1) => {
    loading.value = true
    try {
      if (authStore.isAuthenticated) {
        const response = await api.post('/cart/add/', {
          product_id: productId,
          quantity
        })
        cart.value = response.data
        toast.success('Item added to cart!')
      } else {
        // Handle anonymous cart in localStorage
        const localCart = localStorage.getItem('cart')
        let cartData = localCart ? JSON.parse(localCart) : { items: [], total_items: 0, total_price: '0.00' }
        
        // Find existing item
        const existingItem = cartData.items.find((item: any) => item.product.id === productId)
        
        if (existingItem) {
          existingItem.quantity += quantity
        } else {
          // Fetch product details
          const productResponse = await api.get(`/products/${productId}/`)
          const product = productResponse.data
          
          cartData.items.push({
            id: Date.now(), // Temporary ID
            product: {
              id: product.id,
              name: product.name,
              price: product.price,
              image: product.images[0]?.image || '',
              slug: product.slug
            },
            quantity,
            created_at: new Date().toISOString()
          })
        }
        
        // Recalculate totals
        cartData.total_items = cartData.items.reduce((sum: number, item: any) => sum + item.quantity, 0)
        cartData.total_price = cartData.items.reduce((sum: number, item: any) => 
          sum + (parseFloat(item.product.price) * item.quantity), 0
        ).toFixed(2)
        
        localStorage.setItem('cart', JSON.stringify(cartData))
        cart.value = cartData
        toast.success('Item added to cart!')
      }
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Failed to add item to cart'
      toast.error(message)
    } finally {
      loading.value = false
    }
  }
  
  const updateQuantity = async (itemId: number, quantity: number) => {
    if (quantity <= 0) {
      return removeFromCart(itemId)
    }
    
    loading.value = true
    try {
      if (authStore.isAuthenticated) {
        const response = await api.patch(`/cart/items/${itemId}/`, { quantity })
        cart.value = response.data
      } else {
        // Handle anonymous cart
        const localCart = localStorage.getItem('cart')
        if (localCart) {
          const cartData = JSON.parse(localCart)
          const item = cartData.items.find((item: any) => item.id === itemId)
          
          if (item) {
            item.quantity = quantity
            
            // Recalculate totals
            cartData.total_items = cartData.items.reduce((sum: number, item: any) => sum + item.quantity, 0)
            cartData.total_price = cartData.items.reduce((sum: number, item: any) => 
              sum + (parseFloat(item.product.price) * item.quantity), 0
            ).toFixed(2)
            
            localStorage.setItem('cart', JSON.stringify(cartData))
            cart.value = cartData
          }
        }
      }
      toast.success('Cart updated!')
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Failed to update cart'
      toast.error(message)
    } finally {
      loading.value = false
    }
  }
  
  const removeFromCart = async (itemId: number) => {
    loading.value = true
    try {
      if (authStore.isAuthenticated) {
        const response = await api.delete(`/cart/items/${itemId}/`)
        cart.value = response.data
      } else {
        // Handle anonymous cart
        const localCart = localStorage.getItem('cart')
        if (localCart) {
          const cartData = JSON.parse(localCart)
          cartData.items = cartData.items.filter((item: any) => item.id !== itemId)
          
          // Recalculate totals
          cartData.total_items = cartData.items.reduce((sum: number, item: any) => sum + item.quantity, 0)
          cartData.total_price = cartData.items.reduce((sum: number, item: any) => 
            sum + (parseFloat(item.product.price) * item.quantity), 0
          ).toFixed(2)
          
          localStorage.setItem('cart', JSON.stringify(cartData))
          cart.value = cartData
        }
      }
      toast.success('Item removed from cart!')
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Failed to remove item'
      toast.error(message)
    } finally {
      loading.value = false
    }
  }
  
  const clearCart = async () => {
    loading.value = true
    try {
      if (authStore.isAuthenticated) {
        await api.delete('/cart/clear/')
      } else {
        localStorage.removeItem('cart')
      }
      cart.value = null
      toast.success('Cart cleared!')
    } catch (error: any) {
      const message = error.response?.data?.detail || 'Failed to clear cart'
      toast.error(message)
    } finally {
      loading.value = false
    }
  }
  
  const syncCartOnLogin = async () => {
    // Sync anonymous cart with user cart after login
    const localCart = localStorage.getItem('cart')
    if (localCart && authStore.isAuthenticated) {
      try {
        const cartData = JSON.parse(localCart)
        if (cartData.items.length > 0) {
          await api.post('/cart/sync/', { items: cartData.items })
          localStorage.removeItem('cart')
          await fetchCart()
        }
      } catch (error) {
        console.error('Failed to sync cart:', error)
      }
    }
  }
  
  return {
    // State
    cart,
    loading,
    
    // Getters
    itemCount,
    totalPrice,
    items,
    isEmpty,
    
    // Actions
    fetchCart,
    addToCart,
    updateQuantity,
    removeFromCart,
    clearCart,
    syncCartOnLogin,
  }
})
