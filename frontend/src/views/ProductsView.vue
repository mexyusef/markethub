<template>
  <v-container>
    <v-row>
      <!-- Filters Sidebar -->
      <v-col cols="12" md="3">
        <v-card class="mb-4">
          <v-card-title>Filters</v-card-title>
          <v-card-text>
            <!-- Category Filter -->
            <v-select
              v-model="filters.category"
              :items="categories"
              item-title="name"
              item-value="id"
              label="Category"
              clearable
              variant="outlined"
              density="compact"
              class="mb-3"
            />
            
            <!-- Price Range -->
            <v-range-slider
              v-model="filters.priceRange"
              :max="1000"
              :min="0"
              :step="10"
              label="Price Range"
              class="mb-3"
            />
            <div class="text-caption text-center">
              ${{ filters.priceRange[0] }} - ${{ filters.priceRange[1] }}
            </div>
            
            <!-- Brand Filter -->
            <v-select
              v-model="filters.brand"
              :items="brands"
              item-title="name"
              item-value="id"
              label="Brand"
              clearable
              variant="outlined"
              density="compact"
              class="mb-3"
            />
            
            <!-- Featured Products -->
            <v-checkbox
              v-model="filters.featured"
              label="Featured Products Only"
              density="compact"
            />
            
            <v-btn
              color="primary"
              block
              @click="applyFilters"
              class="mt-3"
            >
              Apply Filters
            </v-btn>
            
            <v-btn
              variant="outlined"
              block
              @click="clearFilters"
              class="mt-2"
            >
              Clear Filters
            </v-btn>
          </v-card-text>
        </v-card>
      </v-col>
      
      <!-- Products Grid -->
      <v-col cols="12" md="9">
        <!-- Search and Sort -->
        <v-row class="mb-4">
          <v-col cols="12" md="8">
            <v-text-field
              v-model="searchQuery"
              placeholder="Search products..."
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              @keyup.enter="searchProducts"
            />
          </v-col>
          <v-col cols="12" md="4">
            <v-select
              v-model="sortBy"
              :items="sortOptions"
              label="Sort by"
              variant="outlined"
              density="compact"
              @update:model-value="sortProducts"
            />
          </v-col>
        </v-row>
        
        <!-- Products Grid -->
        <v-row v-if="!loading">
          <v-col
            cols="12"
            sm="6"
            lg="4"
            v-for="product in products"
            :key="product.id"
          >
            <ProductCard :product="product" />
          </v-col>
        </v-row>
        
        <!-- Loading State -->
        <v-row v-else>
          <v-col cols="12" class="text-center">
            <v-progress-circular
              indeterminate
              color="primary"
              size="64"
            />
            <p class="mt-4">Loading products...</p>
          </v-col>
        </v-row>
        
        <!-- No Products Found -->
        <v-row v-if="!loading && products.length === 0">
          <v-col cols="12" class="text-center">
            <v-icon size="64" color="grey">mdi-package-variant</v-icon>
            <h3 class="text-h5 mt-4">No products found</h3>
            <p class="text-body-1">Try adjusting your filters or search terms.</p>
          </v-col>
        </v-row>
        
        <!-- Pagination -->
        <v-row v-if="totalPages > 1" class="mt-4">
          <v-col cols="12" class="d-flex justify-center">
            <v-pagination
              v-model="currentPage"
              :length="totalPages"
              @update:model-value="loadProducts"
            />
          </v-col>
        </v-row>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ProductCard from '@/components/products/ProductCard.vue'
import { productsAPI } from '@/services/api'

const route = useRoute()
const router = useRouter()

// State
const loading = ref(false)
const products = ref([])
const categories = ref([])
const brands = ref([])
const currentPage = ref(1)
const totalPages = ref(1)
const searchQuery = ref('')
const sortBy = ref('created_at')

// Filters
const filters = ref({
  category: null,
  brand: null,
  priceRange: [0, 1000],
  featured: false
})

// Sort options
const sortOptions = [
  { title: 'Newest', value: '-created_at' },
  { title: 'Oldest', value: 'created_at' },
  { title: 'Price: Low to High', value: 'price' },
  { title: 'Price: High to Low', value: '-price' },
  { title: 'Name: A to Z', value: 'name' },
  { title: 'Name: Z to A', value: '-name' }
]

// Methods
const loadProducts = async (page = 1) => {
  loading.value = true
  try {
    const params = {
      page,
      ordering: sortBy.value,
      search: searchQuery.value,
      ...buildFilterParams()
    }
    
    const response = await productsAPI.getProducts(params)
    products.value = response.data.results
    totalPages.value = Math.ceil(response.data.count / 20)
    currentPage.value = page
  } catch (error) {
    console.error('Failed to load products:', error)
  } finally {
    loading.value = false
  }
}

const buildFilterParams = () => {
  const params: any = {}
  
  if (filters.value.category) {
    params.category = filters.value.category
  }
  
  if (filters.value.brand) {
    params.brand = filters.value.brand
  }
  
  if (filters.value.featured) {
    params.is_featured = true
  }
  
  if (filters.value.priceRange[0] > 0) {
    params.price__gte = filters.value.priceRange[0]
  }
  
  if (filters.value.priceRange[1] < 1000) {
    params.price__lte = filters.value.priceRange[1]
  }
  
  return params
}

const loadCategories = async () => {
  try {
    const response = await productsAPI.getCategories()
    categories.value = response.data
  } catch (error) {
    console.error('Failed to load categories:', error)
  }
}

const searchProducts = () => {
  currentPage.value = 1
  loadProducts()
}

const sortProducts = () => {
  currentPage.value = 1
  loadProducts()
}

const applyFilters = () => {
  currentPage.value = 1
  loadProducts()
}

const clearFilters = () => {
  filters.value = {
    category: null,
    brand: null,
    priceRange: [0, 1000],
    featured: false
  }
  searchQuery.value = ''
  currentPage.value = 1
  loadProducts()
}

// Initialize
onMounted(() => {
  // Get search query from URL
  const urlSearch = route.query.search as string
  if (urlSearch) {
    searchQuery.value = urlSearch
  }
  
  // Get category from URL
  const urlCategory = route.query.category as string
  if (urlCategory) {
    filters.value.category = parseInt(urlCategory)
  }
  
  loadProducts()
  loadCategories()
})
</script>
