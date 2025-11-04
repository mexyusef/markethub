<template>
  <v-container>
    <div v-if="loading" class="text-center pa-8">
      <v-progress-circular indeterminate color="primary" size="64" />
      <p class="mt-4">Loading product...</p>
    </div>
    
    <div v-else-if="product">
      <v-row>
        <!-- Product Images -->
        <v-col cols="12" md="6">
          <v-card>
            <v-img
              :src="currentImage"
              height="400"
              cover
            />
            
            <!-- Image Thumbnails -->
            <v-card-actions v-if="product.images && product.images.length > 1">
              <v-row no-gutters>
                <v-col
                  v-for="(image, index) in product.images"
                  :key="index"
                  cols="3"
                  class="pa-1"
                >
                  <v-img
                    :src="image.image"
                    height="80"
                    cover
                    class="cursor-pointer"
                    @click="currentImage = image.image"
                    :class="{ 'border-primary': currentImage === image.image }"
                  />
                </v-col>
              </v-row>
            </v-card-actions>
          </v-card>
        </v-col>
        
        <!-- Product Info -->
        <v-col cols="12" md="6">
          <h1 class="text-h3 font-weight-bold mb-4">{{ product.name }}</h1>
          
          <!-- Price -->
          <div class="d-flex align-center mb-4">
            <span class="text-h4 font-weight-bold text-primary">
              ${{ product.current_price }}
            </span>
            <span
              v-if="product.is_on_sale"
              class="text-h6 text-decoration-line-through text-grey ml-3"
            >
              ${{ product.price }}
            </span>
            <v-chip
              v-if="product.is_on_sale"
              color="error"
              size="small"
              class="ml-3"
            >
              -{{ product.discount_percentage }}% OFF
            </v-chip>
          </div>
          
          <!-- Description -->
          <p class="text-body-1 mb-4">{{ product.short_description }}</p>
          
          <!-- Stock Status -->
          <div class="mb-4">
            <v-chip
              v-if="product.is_in_stock"
              color="success"
              variant="outlined"
            >
              ✓ In Stock
            </v-chip>
            <v-chip
              v-else
              color="error"
              variant="outlined"
            >
              Out of Stock
            </v-chip>
          </div>
          
          <!-- Quantity and Add to Cart -->
          <div class="d-flex align-center mb-4">
            <v-text-field
              v-model="quantity"
              type="number"
              min="1"
              max="10"
              label="Quantity"
              variant="outlined"
              density="compact"
              style="max-width: 120px;"
              class="mr-4"
            />
            
            <v-btn
              color="primary"
              size="large"
              :disabled="!product.is_in_stock"
              :loading="cartLoading"
              @click="addToCart"
            >
              <v-icon left>mdi-cart-plus</v-icon>
              Add to Cart
            </v-btn>
          </div>
          
          <!-- Wishlist -->
          <v-btn
            variant="outlined"
            color="red"
            class="mb-4"
            @click="toggleWishlist"
          >
            <v-icon left>mdi-heart-outline</v-icon>
            Add to Wishlist
          </v-btn>
          
          <!-- Product Details -->
          <v-expansion-panels class="mb-4">
            <v-expansion-panel title="Product Details">
              <v-expansion-panel-text>
                <div v-html="product.description"></div>
              </v-expansion-panel-text>
            </v-expansion-panel>
            
            <v-expansion-panel title="Specifications">
              <v-expansion-panel-text>
                <v-list density="compact">
                  <v-list-item v-if="product.brand">
                    <v-list-item-title>Brand</v-list-item-title>
                    <v-list-item-subtitle>{{ product.brand.name }}</v-list-item-subtitle>
                  </v-list-item>
                  <v-list-item v-if="product.sku">
                    <v-list-item-title>SKU</v-list-item-title>
                    <v-list-item-subtitle>{{ product.sku }}</v-list-item-subtitle>
                  </v-list-item>
                  <v-list-item v-if="product.weight">
                    <v-list-item-title>Weight</v-list-item-title>
                    <v-list-item-subtitle>{{ product.weight }} kg</v-list-item-subtitle>
                  </v-list-item>
                </v-list>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </v-col>
      </v-row>
      
      <!-- Reviews Section -->
      <v-row class="mt-8">
        <v-col cols="12">
          <h2 class="text-h4 mb-4">Customer Reviews</h2>
          <p class="text-body-1">Reviews functionality will be implemented soon.</p>
        </v-col>
      </v-row>
    </div>
    
    <div v-else class="text-center pa-8">
      <h2 class="text-h4">Product not found</h2>
      <v-btn color="primary" to="/products" class="mt-4">
        Back to Products
      </v-btn>
    </div>
  </v-container>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { productsAPI } from '@/services/api'

const route = useRoute()
const cartStore = useCartStore()

// State
const loading = ref(false)
const product = ref(null)
const quantity = ref(1)
const cartLoading = ref(false)

// Computed
const currentImage = ref('')

// Methods
const loadProduct = async () => {
  loading.value = true
  try {
    const productId = parseInt(route.params.id as string)
    const response = await productsAPI.getProduct(productId)
    product.value = response.data
    
    // Set initial image
    if (product.value.images && product.value.images.length > 0) {
      const primaryImage = product.value.images.find(img => img.is_primary)
      currentImage.value = primaryImage?.image || product.value.images[0].image
    }
  } catch (error) {
    console.error('Failed to load product:', error)
  } finally {
    loading.value = false
  }
}

const addToCart = async () => {
  cartLoading.value = true
  try {
    await cartStore.addToCart(product.value.id, quantity.value)
  } finally {
    cartLoading.value = false
  }
}

const toggleWishlist = () => {
  // Wishlist functionality will be implemented
}

// Initialize
onMounted(() => {
  loadProduct()
})
</script>
