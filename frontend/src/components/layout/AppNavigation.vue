<template>
  <v-app-bar app color="primary" dark>
    <v-app-bar-nav-icon @click="drawer = !drawer" class="d-lg-none" />
    
    <v-toolbar-title>
      <router-link to="/" class="text-decoration-none text-white">
        E-commerce Platform
      </router-link>
    </v-toolbar-title>
    
    <v-spacer />
    
    <!-- Desktop Navigation -->
    <div class="d-none d-lg-flex align-center">
      <v-btn text to="/products">Products</v-btn>
      <v-btn text to="/categories">Categories</v-btn>
      
      <v-spacer />
      
      <!-- Search -->
      <v-text-field
        v-model="searchQuery"
        placeholder="Search products..."
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        density="compact"
        hide-details
        class="mx-4"
        style="max-width: 300px;"
        @keyup.enter="performSearch"
      />
      
      <!-- Cart -->
      <v-btn icon to="/cart" class="mx-2">
        <v-badge :content="cartStore.itemCount" color="error" :model-value="cartStore.itemCount > 0">
          <v-icon>mdi-cart</v-icon>
        </v-badge>
      </v-btn>
      
      <!-- User Menu -->
      <v-menu v-if="authStore.isAuthenticated">
        <template v-slot:activator="{ props }">
          <v-btn icon v-bind="props">
            <v-icon>mdi-account</v-icon>
          </v-btn>
        </template>
        <v-list>
          <v-list-item to="/profile">
            <v-list-item-title>Profile</v-list-item-title>
          </v-list-item>
          <v-list-item to="/orders">
            <v-list-item-title>Orders</v-list-item-title>
          </v-list-item>
          <v-list-item to="/wishlist">
            <v-list-item-title>Wishlist</v-list-item-title>
          </v-list-item>
          <v-divider />
          <v-list-item @click="authStore.logout">
            <v-list-item-title>Logout</v-list-item-title>
          </v-list-item>
        </v-list>
      </v-menu>
      
      <!-- Auth Buttons -->
      <div v-else class="d-flex">
        <v-btn text to="/login">Login</v-btn>
        <v-btn variant="outlined" to="/register" class="ml-2">Register</v-btn>
      </div>
    </div>
  </v-app-bar>
  
  <!-- Mobile Navigation Drawer -->
  <v-navigation-drawer v-model="drawer" temporary>
    <v-list>
      <v-list-item to="/">
        <v-list-item-title>Home</v-list-item-title>
      </v-list-item>
      <v-list-item to="/products">
        <v-list-item-title>Products</v-list-item-title>
      </v-list-item>
      <v-list-item to="/categories">
        <v-list-item-title>Categories</v-list-item-title>
      </v-list-item>
      
      <v-divider />
      
      <template v-if="authStore.isAuthenticated">
        <v-list-item to="/profile">
          <v-list-item-title>Profile</v-list-item-title>
        </v-list-item>
        <v-list-item to="/orders">
          <v-list-item-title>Orders</v-list-item-title>
        </v-list-item>
        <v-list-item to="/wishlist">
          <v-list-item-title>Wishlist</v-list-item-title>
        </v-list-item>
        <v-list-item @click="authStore.logout">
          <v-list-item-title>Logout</v-list-item-title>
        </v-list-item>
      </template>
      
      <template v-else>
        <v-list-item to="/login">
          <v-list-item-title>Login</v-list-item-title>
        </v-list-item>
        <v-list-item to="/register">
          <v-list-item-title>Register</v-list-item-title>
        </v-list-item>
      </template>
    </v-list>
  </v-navigation-drawer>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useCartStore } from '@/stores/cart'

const router = useRouter()
const authStore = useAuthStore()
const cartStore = useCartStore()

const drawer = ref(false)
const searchQuery = ref('')

const performSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({ name: 'search', query: { q: searchQuery.value } })
  }
}
</script>
