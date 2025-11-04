<template>
  <v-footer color="grey-darken-3" class="text-center">
    <v-container>
      <v-row>
        <v-col cols="12" md="4">
          <h3 class="text-h6 mb-3">E-commerce Platform</h3>
          <p class="text-body-2">
            Your one-stop shop for all your needs. Quality products, fast delivery, excellent service.
          </p>
        </v-col>
        
        <v-col cols="12" md="2">
          <h4 class="text-subtitle-1 mb-3">Quick Links</h4>
          <v-list density="compact" color="transparent">
            <v-list-item to="/" class="px-0">
              <v-list-item-title class="text-body-2">Home</v-list-item-title>
            </v-list-item>
            <v-list-item to="/products" class="px-0">
              <v-list-item-title class="text-body-2">Products</v-list-item-title>
            </v-list-item>
            <v-list-item to="/categories" class="px-0">
              <v-list-item-title class="text-body-2">Categories</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-col>
        
        <v-col cols="12" md="2">
          <h4 class="text-subtitle-1 mb-3">Account</h4>
          <v-list density="compact" color="transparent">
            <v-list-item to="/profile" class="px-0">
              <v-list-item-title class="text-body-2">My Account</v-list-item-title>
            </v-list-item>
            <v-list-item to="/orders" class="px-0">
              <v-list-item-title class="text-body-2">Order History</v-list-item-title>
            </v-list-item>
            <v-list-item to="/wishlist" class="px-0">
              <v-list-item-title class="text-body-2">Wishlist</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-col>
        
        <v-col cols="12" md="2">
          <h4 class="text-subtitle-1 mb-3">Support</h4>
          <v-list density="compact" color="transparent">
            <v-list-item class="px-0">
              <v-list-item-title class="text-body-2">Help Center</v-list-item-title>
            </v-list-item>
            <v-list-item class="px-0">
              <v-list-item-title class="text-body-2">Contact Us</v-list-item-title>
            </v-list-item>
            <v-list-item class="px-0">
              <v-list-item-title class="text-body-2">Shipping Info</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-col>
        
        <v-col cols="12" md="2">
          <h4 class="text-subtitle-1 mb-3">Follow Us</h4>
          <div class="d-flex justify-center justify-md-start">
            <v-btn icon size="small" class="mx-1">
              <v-icon>mdi-facebook</v-icon>
            </v-btn>
            <v-btn icon size="small" class="mx-1">
              <v-icon>mdi-twitter</v-icon>
            </v-btn>
            <v-btn icon size="small" class="mx-1">
              <v-icon>mdi-instagram</v-icon>
            </v-btn>
            <v-btn icon size="small" class="mx-1">
              <v-icon>mdi-linkedin</v-icon>
            </v-btn>
          </div>
        </v-col>
      </v-row>
      
      <v-divider class="my-4" />
      
      <v-row>
        <v-col cols="12" class="text-center">
          <p class="text-body-2 mb-0">
            © {{ currentYear }} E-commerce Platform. All rights reserved. | 
            <a href="#" class="text-decoration-none">Privacy Policy</a> | 
            <a href="#" class="text-decoration-none">Terms of Service</a>
          </p>
        </v-col>
      </v-row>
    </v-container>
  </v-footer>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const currentYear = computed(() => new Date().getFullYear())
</script>
