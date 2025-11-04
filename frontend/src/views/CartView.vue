<template>
  <v-container>
    <v-row>
      <v-col cols="12">
        <h1 class="text-h3 font-weight-bold mb-6">Shopping Cart</h1>
      </v-col>
    </v-row>
    
    <!-- Empty Cart -->
    <v-row v-if="cartStore.isEmpty && !cartStore.loading">
      <v-col cols="12" class="text-center">
        <v-icon size="120" color="grey-lighten-2">mdi-cart-outline</v-icon>
        <h2 class="text-h4 mt-4 mb-2">Your cart is empty</h2>
        <p class="text-body-1 mb-6">Add some products to get started!</p>
        <v-btn
          color="primary"
          size="large"
          to="/products"
        >
          Continue Shopping
        </v-btn>
      </v-col>
    </v-row>
    
    <!-- Cart Items -->
    <v-row v-else>
      <v-col cols="12" md="8">
        <v-card>
          <v-card-title>Cart Items ({{ cartStore.itemCount }})</v-card-title>
          
          <v-divider />
          
          <!-- Loading State -->
          <div v-if="cartStore.loading" class="text-center pa-8">
            <v-progress-circular indeterminate color="primary" size="64" />
            <p class="mt-4">Loading cart...</p>
          </div>
          
          <!-- Cart Items List -->
          <div v-else>
            <v-list>
              <template v-for="(item, index) in cartStore.items" :key="item.id">
                <v-list-item class="pa-4">
                  <template v-slot:prepend>
                    <v-avatar size="80" rounded="lg">
                      <v-img
                        :src="item.product.image || 'https://via.placeholder.com/80x80'"
                        :alt="item.product.name"
                      />
                    </v-avatar>
                  </template>
                  
                  <v-list-item-title class="text-h6 mb-2">
                    <router-link
                      :to="{ name: 'product-detail', params: { id: item.product.id } }"
                      class="text-decoration-none text-primary"
                    >
                      {{ item.product.name }}
                    </router-link>
                  </v-list-item-title>
                  
                  <v-list-item-subtitle class="mb-3">
                    <div class="d-flex align-center">
                      <span class="text-h6 font-weight-bold text-primary mr-2">
                        ${{ item.product.price }}
                      </span>
                      <span class="text-body-2">each</span>
                    </div>
                  </v-list-item-subtitle>
                  
                  <!-- Quantity Controls -->
                  <div class="d-flex align-center mb-2">
                    <v-btn
                      icon
                      size="small"
                      variant="outlined"
                      @click="decreaseQuantity(item)"
                      :disabled="item.quantity <= 1 || cartStore.loading"
                    >
                      <v-icon>mdi-minus</v-icon>
                    </v-btn>
                    
                    <v-text-field
                      :model-value="item.quantity"
                      type="number"
                      min="1"
                      max="99"
                      variant="outlined"
                      density="compact"
                      hide-details
                      class="mx-2"
                      style="max-width: 80px;"
                      @update:model-value="updateQuantity(item, $event)"
                      :disabled="cartStore.loading"
                    />
                    
                    <v-btn
                      icon
                      size="small"
                      variant="outlined"
                      @click="increaseQuantity(item)"
                      :disabled="cartStore.loading"
                    >
                      <v-icon>mdi-plus</v-icon>
                    </v-btn>
                  </div>
                  
                  <!-- Item Total -->
                  <div class="d-flex justify-space-between align-center">
                    <span class="text-h6 font-weight-bold">
                      ${{ (parseFloat(item.product.price) * item.quantity).toFixed(2) }}
                    </span>
                    
                    <v-btn
                      icon
                      color="error"
                      variant="text"
                      @click="removeItem(item)"
                      :disabled="cartStore.loading"
                    >
                      <v-icon>mdi-delete</v-icon>
                    </v-btn>
                  </div>
                </v-list-item>
                
                <v-divider v-if="index < cartStore.items.length - 1" />
              </template>
            </v-list>
          </div>
        </v-card>
        
        <!-- Continue Shopping -->
        <div class="mt-4">
          <v-btn
            variant="outlined"
            to="/products"
            prepend-icon="mdi-arrow-left"
          >
            Continue Shopping
          </v-btn>
          
          <v-btn
            color="error"
            variant="outlined"
            class="ml-2"
            @click="clearCart"
            :disabled="cartStore.loading || cartStore.isEmpty"
          >
            Clear Cart
          </v-btn>
        </div>
      </v-col>
      
      <!-- Order Summary -->
      <v-col cols="12" md="4">
        <v-card class="sticky-top">
          <v-card-title>Order Summary</v-card-title>
          
          <v-divider />
          
          <v-card-text>
            <div class="d-flex justify-space-between mb-2">
              <span>Subtotal ({{ cartStore.itemCount }} items):</span>
              <span class="font-weight-bold">${{ cartStore.totalPrice }}</span>
            </div>
            
            <div class="d-flex justify-space-between mb-2">
              <span>Shipping:</span>
              <span>Free</span>
            </div>
            
            <div class="d-flex justify-space-between mb-2">
              <span>Tax:</span>
              <span>Calculated at checkout</span>
            </div>
            
            <v-divider class="my-3" />
            
            <div class="d-flex justify-space-between text-h6 font-weight-bold">
              <span>Total:</span>
              <span class="text-primary">${{ cartStore.totalPrice }}</span>
            </div>
          </v-card-text>
          
          <v-card-actions class="pa-4">
            <v-btn
              color="primary"
              size="large"
              block
              to="/checkout"
              :disabled="cartStore.isEmpty || cartStore.loading"
            >
              Proceed to Checkout
            </v-btn>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useCartStore } from '@/stores/cart'
import { useToast } from 'vue-toastification'

const cartStore = useCartStore()
const toast = useToast()

// Methods
const updateQuantity = async (item: any, newQuantity: string | number) => {
  const quantity = parseInt(newQuantity.toString())
  if (quantity > 0 && quantity !== item.quantity) {
    await cartStore.updateQuantity(item.id, quantity)
  }
}

const increaseQuantity = async (item: any) => {
  await cartStore.updateQuantity(item.id, item.quantity + 1)
}

const decreaseQuantity = async (item: any) => {
  if (item.quantity > 1) {
    await cartStore.updateQuantity(item.id, item.quantity - 1)
  }
}

const removeItem = async (item: any) => {
  await cartStore.removeFromCart(item.id)
}

const clearCart = async () => {
  if (confirm('Are you sure you want to clear your cart?')) {
    await cartStore.clearCart()
  }
}

// Initialize
onMounted(() => {
  cartStore.fetchCart()
})
</script>

<style scoped>
.sticky-top {
  position: sticky;
  top: 20px;
}
</style>
