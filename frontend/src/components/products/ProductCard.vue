<template>
  <v-card class="product-card" elevation="2">
    <!-- Product Image -->
    <div class="position-relative">
      <v-img
        :src="productImage"
        height="200"
        cover
        class="cursor-pointer"
        @click="goToProduct"
      >
        <template v-slot:placeholder>
          <div class="d-flex align-center justify-center fill-height">
            <v-progress-circular indeterminate color="grey-lighten-5" />
          </div>
        </template>
      </v-img>
      
      <!-- Sale Badge -->
      <v-chip
        v-if="product.is_on_sale"
        color="error"
        size="small"
        class="sale-badge"
      >
        -{{ product.discount_percentage }}%
      </v-chip>
      
      <!-- Wishlist Button -->
      <v-btn
        icon
        size="small"
        color="white"
        class="wishlist-btn"
        @click="toggleWishlist"
        :loading="wishlistLoading"
      >
        <v-icon :color="isInWishlist ? 'red' : 'grey'">
          {{ isInWishlist ? 'mdi-heart' : 'mdi-heart-outline' }}
        </v-icon>
      </v-btn>
    </div>
    
    <!-- Product Info -->
    <v-card-title class="text-h6 pa-3 pb-1">
      <div class="text-truncate cursor-pointer" @click="goToProduct">
        {{ product.name }}
      </div>
    </v-card-title>
    
    <v-card-subtitle class="pa-3 pt-0">
      <div v-if="product.brand" class="text-caption text-grey-darken-1">
        {{ product.brand.name }}
      </div>
      <div v-if="product.category" class="text-caption text-grey-darken-1">
        {{ product.category.name }}
      </div>
    </v-card-subtitle>
    
    <!-- Price -->
    <v-card-text class="pa-3 pt-0">
      <div class="d-flex align-center">
        <span class="text-h6 font-weight-bold text-primary">
          ${{ product.current_price }}
        </span>
        <span
          v-if="product.is_on_sale"
          class="text-decoration-line-through text-grey ml-2"
        >
          ${{ product.price }}
        </span>
      </div>
      
      <!-- Stock Status -->
      <div class="mt-2">
        <v-chip
          v-if="product.is_in_stock"
          color="success"
          size="small"
          variant="outlined"
        >
          In Stock
        </v-chip>
        <v-chip
          v-else
          color="error"
          size="small"
          variant="outlined"
        >
          Out of Stock
        </v-chip>
        
        <v-chip
          v-if="product.is_low_stock && product.is_in_stock"
          color="warning"
          size="small"
          variant="outlined"
          class="ml-1"
        >
          Low Stock
        </v-chip>
      </div>
      
      <!-- Rating -->
      <div v-if="product.average_rating" class="mt-2 d-flex align-center">
        <v-rating
          :model-value="product.average_rating"
          color="amber"
          density="compact"
          readonly
          size="small"
        />
        <span class="text-caption ml-1">
          ({{ product.review_count }})
        </span>
      </div>
    </v-card-text>
    
    <!-- Actions -->
    <v-card-actions class="pa-3 pt-0">
      <v-btn
        color="primary"
        variant="outlined"
        block
        :disabled="!product.is_in_stock"
        :loading="cartLoading"
        @click="addToCart"
      >
        <v-icon left>mdi-cart-plus</v-icon>
        Add to Cart
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useToast } from 'vue-toastification'

interface Product {
  id: number
  name: string
  slug: string
  price: string
  current_price: string
  is_on_sale: boolean
  discount_percentage: number
  is_in_stock: boolean
  is_low_stock: boolean
  images: Array<{ image: string; is_primary: boolean }>
  brand?: { name: string }
  category?: { name: string }
  average_rating?: number
  review_count?: number
}

interface Props {
  product: Product
}

const props = defineProps<Props>()

const router = useRouter()
const cartStore = useCartStore()
const toast = useToast()

// State
const cartLoading = ref(false)
const wishlistLoading = ref(false)
const isInWishlist = ref(false) // This would be managed by a wishlist store

// Computed
const productImage = computed(() => {
  const primaryImage = props.product.images?.find(img => img.is_primary)
  return primaryImage?.image || props.product.images?.[0]?.image || 'https://via.placeholder.com/300x200?text=No+Image'
})

// Methods
const goToProduct = () => {
  router.push({ name: 'product-detail', params: { id: props.product.id } })
}

const addToCart = async () => {
  cartLoading.value = true
  try {
    await cartStore.addToCart(props.product.id, 1)
  } finally {
    cartLoading.value = false
  }
}

const toggleWishlist = async () => {
  wishlistLoading.value = true
  try {
    // Wishlist functionality would be implemented here
    isInWishlist.value = !isInWishlist.value
    toast.success(isInWishlist.value ? 'Added to wishlist' : 'Removed from wishlist')
  } finally {
    wishlistLoading.value = false
  }
}
</script>

<style scoped>
.product-card {
  transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15) !important;
}

.sale-badge {
  position: absolute;
  top: 8px;
  left: 8px;
  z-index: 1;
}

.wishlist-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  z-index: 1;
}

.v-card-actions {
  margin-top: auto;
}
</style>
