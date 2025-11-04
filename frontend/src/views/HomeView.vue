<template>
  <div>
    <!-- Hero Section -->
    <v-container fluid class="pa-0">
      <v-row no-gutters>
        <v-col cols="12">
          <v-card
            class="hero-section"
            height="500"
            color="primary"
            dark
          >
            <v-card-text class="d-flex align-center justify-center h-100">
              <div class="text-center">
                <h1 class="text-h2 font-weight-bold mb-4">
                  Welcome to E-commerce Platform
                </h1>
                <p class="text-h6 mb-6">
                  Discover amazing products at unbeatable prices
                </p>
                <v-btn
                  size="large"
                  variant="outlined"
                  color="white"
                  to="/products"
                >
                  Shop Now
                </v-btn>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- Features Section -->
    <v-container class="py-12">
      <v-row>
        <v-col cols="12" class="text-center mb-8">
          <h2 class="text-h3 font-weight-bold">Why Choose Us?</h2>
          <p class="text-h6 text-grey-darken-1 mt-4">
            We provide the best shopping experience with quality products and excellent service
          </p>
        </v-col>
      </v-row>
      
      <v-row>
        <v-col cols="12" md="4" v-for="feature in features" :key="feature.title">
          <v-card class="text-center pa-6" elevation="2">
            <v-icon size="64" color="primary" class="mb-4">
              {{ feature.icon }}
            </v-icon>
            <h3 class="text-h5 font-weight-bold mb-3">
              {{ feature.title }}
            </h3>
            <p class="text-body-1">
              {{ feature.description }}
            </p>
          </v-card>
        </v-col>
      </v-row>
    </v-container>

    <!-- Featured Products Section -->
    <v-container class="py-12">
      <v-row>
        <v-col cols="12" class="text-center mb-8">
          <h2 class="text-h3 font-weight-bold">Featured Products</h2>
          <p class="text-h6 text-grey-darken-1 mt-4">
            Check out our most popular items
          </p>
        </v-col>
      </v-row>
      
      <v-row>
        <v-col cols="12" sm="6" md="3" v-for="product in featuredProducts" :key="product.id">
          <v-card elevation="2" class="product-card">
            <v-img
              :src="product.image"
              height="200"
              cover
              class="cursor-pointer"
              @click="goToProduct(product.id)"
            />
            <v-card-title class="text-h6">
              {{ product.name }}
            </v-card-title>
            <v-card-subtitle>
              ${{ product.price }}
            </v-card-subtitle>
            <v-card-actions>
              <v-btn
                color="primary"
                variant="outlined"
                block
                @click="addToCart(product.id)"
                :loading="loading"
              >
                Add to Cart
              </v-btn>
            </v-card-actions>
          </v-card>
        </v-col>
      </v-row>
      
      <v-row class="mt-8">
        <v-col cols="12" class="text-center">
          <v-btn
            size="large"
            color="primary"
            to="/products"
          >
            View All Products
          </v-btn>
        </v-col>
      </v-row>
    </v-container>

    <!-- Newsletter Section -->
    <v-container fluid class="newsletter-section py-12" color="grey-lighten-4">
      <v-container>
        <v-row>
          <v-col cols="12" class="text-center">
            <h2 class="text-h3 font-weight-bold mb-4">
              Stay Updated
            </h2>
            <p class="text-h6 text-grey-darken-1 mb-6">
              Subscribe to our newsletter for the latest deals and updates
            </p>
            
            <v-row justify="center">
              <v-col cols="12" md="6">
                <v-text-field
                  v-model="email"
                  label="Enter your email"
                  variant="outlined"
                  append-inner-icon="mdi-send"
                  @click:append-inner="subscribe"
                  @keyup.enter="subscribe"
                />
              </v-col>
            </v-row>
          </v-col>
        </v-row>
      </v-container>
    </v-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useToast } from 'vue-toastification'

const router = useRouter()
const cartStore = useCartStore()
const toast = useToast()

const loading = ref(false)
const email = ref('')

const features = [
  {
    icon: 'mdi-truck-fast',
    title: 'Fast Delivery',
    description: 'Get your orders delivered quickly with our express shipping options.'
  },
  {
    icon: 'mdi-shield-check',
    title: 'Secure Shopping',
    description: 'Shop with confidence knowing your data and payments are secure.'
  },
  {
    icon: 'mdi-headset',
    title: '24/7 Support',
    description: 'Our customer support team is always here to help you.'
  }
]

const featuredProducts = ref([
  {
    id: 1,
    name: 'Sample Product 1',
    price: '29.99',
    image: 'https://via.placeholder.com/300x200?text=Product+1'
  },
  {
    id: 2,
    name: 'Sample Product 2',
    price: '49.99',
    image: 'https://via.placeholder.com/300x200?text=Product+2'
  },
  {
    id: 3,
    name: 'Sample Product 3',
    price: '19.99',
    image: 'https://via.placeholder.com/300x200?text=Product+3'
  },
  {
    id: 4,
    name: 'Sample Product 4',
    price: '39.99',
    image: 'https://via.placeholder.com/300x200?text=Product+4'
  }
])

const goToProduct = (productId: number) => {
  router.push({ name: 'product-detail', params: { id: productId } })
}

const addToCart = async (productId: number) => {
  loading.value = true
  try {
    await cartStore.addToCart(productId, 1)
  } finally {
    loading.value = false
  }
}

const subscribe = () => {
  if (email.value) {
    toast.success('Thank you for subscribing!')
    email.value = ''
  } else {
    toast.error('Please enter a valid email address')
  }
}

onMounted(() => {
  // Fetch featured products from API
  // This would be replaced with actual API call
})
</script>

<style scoped>
.hero-section {
  background: linear-gradient(45deg, #1976D2 30%, #42A5F5 90%);
}

.product-card {
  transition: transform 0.2s ease-in-out;
}

.product-card:hover {
  transform: translateY(-4px);
}

.newsletter-section {
  background-color: #f5f5f5;
}
</style>
