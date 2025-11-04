<template>
  <v-container class="fill-height">
    <v-row justify="center" align="center">
      <v-col cols="12" sm="8" md="6" lg="4">
        <v-card elevation="8" class="pa-4">
          <v-card-title class="text-center text-h4 font-weight-bold mb-4">
            Login
          </v-card-title>
          
          <v-form @submit.prevent="handleLogin" ref="form">
            <v-text-field
              v-model="credentials.email"
              label="Email"
              type="email"
              prepend-inner-icon="mdi-email"
              :rules="emailRules"
              required
              class="mb-3"
            />
            
            <v-text-field
              v-model="credentials.password"
              label="Password"
              :type="showPassword ? 'text' : 'password'"
              prepend-inner-icon="mdi-lock"
              :append-inner-icon="showPassword ? 'mdi-eye' : 'mdi-eye-off'"
              @click:append-inner="showPassword = !showPassword"
              :rules="passwordRules"
              required
              class="mb-3"
            />
            
            <v-row class="mb-3">
              <v-col cols="6">
                <v-checkbox
                  v-model="rememberMe"
                  label="Remember me"
                  density="compact"
                />
              </v-col>
              <v-col cols="6" class="text-right">
                <v-btn
                  variant="text"
                  size="small"
                  color="primary"
                  @click="forgotPassword"
                >
                  Forgot Password?
                </v-btn>
              </v-col>
            </v-row>
            
            <v-btn
              type="submit"
              color="primary"
              size="large"
              block
              :loading="authStore.loading"
              class="mb-4"
            >
              Login
            </v-btn>
          </v-form>
          
          <v-divider class="mb-4" />
          
          <!-- Social Login -->
          <div class="text-center mb-4">
            <p class="text-body-2 mb-3">Or login with</p>
            <v-btn
              variant="outlined"
              color="red"
              class="mr-2"
              @click="loginWithGoogle"
            >
              <v-icon left>mdi-google</v-icon>
              Google
            </v-btn>
            <v-btn
              variant="outlined"
              color="grey-darken-3"
              @click="loginWithGitHub"
            >
              <v-icon left>mdi-github</v-icon>
              GitHub
            </v-btn>
          </div>
          
          <v-divider class="mb-4" />
          
          <!-- Register Link -->
          <div class="text-center">
            <p class="text-body-2">
              Don't have an account?
              <router-link to="/register" class="text-decoration-none text-primary">
                Sign up here
              </router-link>
            </p>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'vue-toastification'

const router = useRouter()
const authStore = useAuthStore()
const toast = useToast()

// Form ref
const form = ref()

// State
const showPassword = ref(false)
const rememberMe = ref(false)

// Form data
const credentials = reactive({
  email: '',
  password: ''
})

// Validation rules
const emailRules = [
  (v: string) => !!v || 'Email is required',
  (v: string) => /.+@.+\..+/.test(v) || 'Email must be valid'
]

const passwordRules = [
  (v: string) => !!v || 'Password is required',
  (v: string) => v.length >= 6 || 'Password must be at least 6 characters'
]

// Methods
const handleLogin = async () => {
  const { valid } = await form.value.validate()
  
  if (!valid) return
  
  const result = await authStore.login(credentials)
  
  if (result.success) {
    // Redirect will be handled by the auth store
  }
}

const forgotPassword = () => {
  toast.info('Forgot password functionality will be implemented soon')
}

const loginWithGoogle = () => {
  toast.info('Google OAuth will be implemented soon')
}

const loginWithGitHub = () => {
  toast.info('GitHub OAuth will be implemented soon')
}
</script>

<style scoped>
.fill-height {
  min-height: 100vh;
}
</style>
