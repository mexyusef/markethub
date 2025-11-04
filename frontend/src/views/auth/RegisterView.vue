<template>
  <v-container class="fill-height">
    <v-row justify="center" align="center">
      <v-col cols="12" sm="8" md="6" lg="5">
        <v-card elevation="8" class="pa-4">
          <v-card-title class="text-center text-h4 font-weight-bold mb-4">
            Create Account
          </v-card-title>
          
          <v-form @submit.prevent="handleRegister" ref="form">
            <v-row>
              <v-col cols="6">
                <v-text-field
                  v-model="formData.first_name"
                  label="First Name"
                  prepend-inner-icon="mdi-account"
                  :rules="nameRules"
                  required
                />
              </v-col>
              <v-col cols="6">
                <v-text-field
                  v-model="formData.last_name"
                  label="Last Name"
                  :rules="nameRules"
                  required
                />
              </v-col>
            </v-row>
            
            <v-text-field
              v-model="formData.email"
              label="Email"
              type="email"
              prepend-inner-icon="mdi-email"
              :rules="emailRules"
              required
              class="mb-3"
            />
            
            <v-text-field
              v-model="formData.password"
              label="Password"
              :type="showPassword ? 'text' : 'password'"
              prepend-inner-icon="mdi-lock"
              :append-inner-icon="showPassword ? 'mdi-eye' : 'mdi-eye-off'"
              @click:append-inner="showPassword = !showPassword"
              :rules="passwordRules"
              required
              class="mb-3"
            />
            
            <v-text-field
              v-model="formData.password_confirm"
              label="Confirm Password"
              :type="showConfirmPassword ? 'text' : 'password'"
              prepend-inner-icon="mdi-lock-check"
              :append-inner-icon="showConfirmPassword ? 'mdi-eye' : 'mdi-eye-off'"
              @click:append-inner="showConfirmPassword = !showConfirmPassword"
              :rules="confirmPasswordRules"
              required
              class="mb-3"
            />
            
            <v-checkbox
              v-model="formData.newsletter_subscription"
              label="Subscribe to newsletter for updates and offers"
              density="compact"
              class="mb-3"
            />
            
            <v-checkbox
              v-model="agreeToTerms"
              :rules="termsRules"
              density="compact"
              class="mb-4"
            >
              <template v-slot:label>
                <span>
                  I agree to the 
                  <a href="#" class="text-primary text-decoration-none">Terms of Service</a>
                  and 
                  <a href="#" class="text-primary text-decoration-none">Privacy Policy</a>
                </span>
              </template>
            </v-checkbox>
            
            <v-btn
              type="submit"
              color="primary"
              size="large"
              block
              :loading="authStore.loading"
              class="mb-4"
            >
              Create Account
            </v-btn>
          </v-form>
          
          <v-divider class="mb-4" />
          
          <!-- Login Link -->
          <div class="text-center">
            <p class="text-body-2">
              Already have an account?
              <router-link to="/login" class="text-decoration-none text-primary">
                Sign in here
              </router-link>
            </p>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// Form ref
const form = ref()

// State
const showPassword = ref(false)
const showConfirmPassword = ref(false)
const agreeToTerms = ref(false)

// Form data
const formData = reactive({
  first_name: '',
  last_name: '',
  email: '',
  password: '',
  password_confirm: '',
  newsletter_subscription: true
})

// Validation rules
const nameRules = [
  (v: string) => !!v || 'Name is required',
  (v: string) => v.length >= 2 || 'Name must be at least 2 characters'
]

const emailRules = [
  (v: string) => !!v || 'Email is required',
  (v: string) => /.+@.+\..+/.test(v) || 'Email must be valid'
]

const passwordRules = [
  (v: string) => !!v || 'Password is required',
  (v: string) => v.length >= 8 || 'Password must be at least 8 characters',
  (v: string) => /(?=.*[a-z])/.test(v) || 'Password must contain at least one lowercase letter',
  (v: string) => /(?=.*[A-Z])/.test(v) || 'Password must contain at least one uppercase letter',
  (v: string) => /(?=.*\d)/.test(v) || 'Password must contain at least one number'
]

const confirmPasswordRules = [
  (v: string) => !!v || 'Please confirm your password',
  (v: string) => v === formData.password || 'Passwords do not match'
]

const termsRules = [
  (v: boolean) => !!v || 'You must agree to the terms and conditions'
]

// Methods
const handleRegister = async () => {
  const { valid } = await form.value.validate()
  
  if (!valid) return
  
  const result = await authStore.register(formData)
  
  if (result.success) {
    // Redirect will be handled by the auth store
  }
}
</script>

<style scoped>
.fill-height {
  min-height: 100vh;
}
</style>
