<template>
  <v-card>
    <v-card-title>
      <v-icon left>mdi-image-plus</v-icon>
      Upload Product Images
    </v-card-title>
    
    <v-card-text>
      <!-- File Upload Area -->
      <v-file-input
        v-model="selectedFiles"
        label="Select Images"
        multiple
        accept="image/*"
        prepend-icon="mdi-camera"
        show-size
        chips
        @change="onFilesSelected"
      />
      
      <!-- Upload Progress -->
      <div v-if="uploads.length > 0" class="mt-4">
        <h4 class="text-h6 mb-3">Upload Progress</h4>
        
        <v-card
          v-for="upload in uploads"
          :key="upload.id"
          class="mb-3"
          variant="outlined"
        >
          <v-card-text>
            <div class="d-flex align-center mb-2">
              <v-icon
                :color="getStatusColor(upload.status)"
                class="mr-2"
              >
                {{ getStatusIcon(upload.status) }}
              </v-icon>
              <span class="font-weight-medium">{{ upload.file.name }}</span>
              <v-spacer />
              <v-chip
                :color="getStatusColor(upload.status)"
                size="small"
                variant="outlined"
              >
                {{ upload.status }}
              </v-chip>
            </div>
            
            <!-- Upload Progress Bar -->
            <v-progress-linear
              v-if="upload.status === 'uploading'"
              :model-value="upload.progress"
              color="primary"
              height="6"
              class="mb-2"
            />
            
            <!-- Processing Progress -->
            <div v-if="upload.status === 'processing'" class="mb-2">
              <v-progress-linear
                indeterminate
                color="orange"
                height="6"
              />
              <p class="text-caption mt-1">Processing image...</p>
            </div>
            
            <!-- Error Message -->
            <v-alert
              v-if="upload.status === 'error'"
              type="error"
              density="compact"
              class="mb-2"
            >
              {{ upload.error }}
            </v-alert>
            
            <!-- Success Info -->
            <div v-if="upload.status === 'completed'" class="mb-2">
              <p class="text-caption text-success">
                Image uploaded and processed successfully!
              </p>
              
              <!-- Processed Image Sizes -->
              <div v-if="upload.processedImages" class="mt-2">
                <p class="text-caption font-weight-medium">Available sizes:</p>
                <v-chip-group>
                  <v-chip
                    v-for="(url, size) in upload.processedImages"
                    :key="size"
                    size="small"
                    variant="outlined"
                    @click="previewImage(url)"
                  >
                    {{ size }}
                  </v-chip>
                </v-chip-group>
              </div>
            </div>
            
            <!-- Actions -->
            <div class="d-flex justify-end">
              <v-btn
                v-if="upload.status === 'error'"
                size="small"
                color="primary"
                variant="outlined"
                @click="retryUpload(upload)"
              >
                Retry
              </v-btn>
              
              <v-btn
                v-if="upload.status === 'completed'"
                size="small"
                color="orange"
                variant="outlined"
                @click="reprocessImage(upload)"
                class="ml-2"
              >
                Reprocess
              </v-btn>
              
              <v-btn
                size="small"
                color="error"
                variant="text"
                @click="removeUpload(upload)"
                class="ml-2"
              >
                Remove
              </v-btn>
            </div>
          </v-card-text>
        </v-card>
      </div>
      
      <!-- Upload Button -->
      <div class="mt-4">
        <v-btn
          color="primary"
          :disabled="selectedFiles.length === 0 || uploading"
          :loading="uploading"
          @click="uploadFiles"
        >
          <v-icon left>mdi-upload</v-icon>
          Upload {{ selectedFiles.length }} Image{{ selectedFiles.length !== 1 ? 's' : '' }}
        </v-btn>
        
        <v-btn
          v-if="uploads.length > 0"
          variant="outlined"
          class="ml-2"
          @click="clearAll"
        >
          Clear All
        </v-btn>
      </div>
    </v-card-text>
    
    <!-- Image Preview Dialog -->
    <v-dialog v-model="previewDialog" max-width="800">
      <v-card>
        <v-card-title>
          Image Preview
          <v-spacer />
          <v-btn icon @click="previewDialog = false">
            <v-icon>mdi-close</v-icon>
          </v-btn>
        </v-card-title>
        <v-card-text class="text-center">
          <v-img
            :src="previewUrl"
            max-height="600"
            contain
          />
        </v-card-text>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useToast } from 'vue-toastification'
import api from '@/services/api'

interface Upload {
  id: string
  file: File
  status: 'pending' | 'uploading' | 'processing' | 'completed' | 'error'
  progress: number
  error?: string
  imageId?: number
  processedImages?: Record<string, string>
}

interface Props {
  productId: number
}

const props = defineProps<Props>()
const emit = defineEmits(['uploaded', 'error'])

const toast = useToast()

// State
const selectedFiles = ref<File[]>([])
const uploads = ref<Upload[]>([])
const uploading = ref(false)
const previewDialog = ref(false)
const previewUrl = ref('')

// Methods
const onFilesSelected = () => {
  // Validate files
  const validFiles = selectedFiles.value.filter(file => {
    if (!file.type.startsWith('image/')) {
      toast.error(`${file.name} is not an image file`)
      return false
    }
    
    if (file.size > 10 * 1024 * 1024) { // 10MB
      toast.error(`${file.name} is too large (max 10MB)`)
      return false
    }
    
    return true
  })
  
  selectedFiles.value = validFiles
}

const uploadFiles = async () => {
  if (selectedFiles.value.length === 0) return
  
  uploading.value = true
  
  // Create upload objects
  const newUploads: Upload[] = selectedFiles.value.map(file => ({
    id: Math.random().toString(36).substr(2, 9),
    file,
    status: 'pending',
    progress: 0
  }))
  
  uploads.value.push(...newUploads)
  
  // Upload files sequentially
  for (const upload of newUploads) {
    await uploadSingleFile(upload)
  }
  
  uploading.value = false
  selectedFiles.value = []
}

const uploadSingleFile = async (upload: Upload) => {
  try {
    upload.status = 'uploading'
    
    const formData = new FormData()
    formData.append('image', upload.file)
    formData.append('alt_text', upload.file.name)
    
    const response = await api.post(
      `/products/${props.productId}/images/upload/`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        },
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            upload.progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          }
        }
      }
    )
    
    upload.imageId = response.data.id
    upload.status = 'processing'
    
    // Poll for processing status
    await pollProcessingStatus(upload)
    
  } catch (error: any) {
    upload.status = 'error'
    upload.error = error.response?.data?.error || 'Upload failed'
    emit('error', error)
  }
}

const pollProcessingStatus = async (upload: Upload) => {
  const maxAttempts = 30 // 5 minutes with 10-second intervals
  let attempts = 0
  
  const poll = async () => {
    try {
      const response = await api.get(`/products/images/${upload.imageId}/status/`)
      const data = response.data
      
      if (data.is_processed) {
        upload.status = 'completed'
        upload.processedImages = data.processed_images
        emit('uploaded', data)
        return
      }
      
      if (data.processing_status === 'failed') {
        upload.status = 'error'
        upload.error = 'Image processing failed'
        return
      }
      
      attempts++
      if (attempts < maxAttempts) {
        setTimeout(poll, 10000) // Poll every 10 seconds
      } else {
        upload.status = 'error'
        upload.error = 'Processing timeout'
      }
      
    } catch (error) {
      upload.status = 'error'
      upload.error = 'Failed to check processing status'
    }
  }
  
  // Start polling after a short delay
  setTimeout(poll, 5000)
}

const retryUpload = async (upload: Upload) => {
  upload.status = 'pending'
  upload.progress = 0
  upload.error = undefined
  await uploadSingleFile(upload)
}

const reprocessImage = async (upload: Upload) => {
  if (!upload.imageId) return
  
  try {
    upload.status = 'processing'
    await api.post(`/products/images/${upload.imageId}/reprocess/`)
    await pollProcessingStatus(upload)
  } catch (error: any) {
    upload.status = 'error'
    upload.error = error.response?.data?.error || 'Reprocessing failed'
  }
}

const removeUpload = (upload: Upload) => {
  const index = uploads.value.indexOf(upload)
  if (index > -1) {
    uploads.value.splice(index, 1)
  }
}

const clearAll = () => {
  uploads.value = []
  selectedFiles.value = []
}

const previewImage = (url: string) => {
  previewUrl.value = url
  previewDialog.value = true
}

const getStatusColor = (status: string) => {
  switch (status) {
    case 'completed': return 'success'
    case 'error': return 'error'
    case 'processing': return 'orange'
    case 'uploading': return 'primary'
    default: return 'grey'
  }
}

const getStatusIcon = (status: string) => {
  switch (status) {
    case 'completed': return 'mdi-check-circle'
    case 'error': return 'mdi-alert-circle'
    case 'processing': return 'mdi-cog'
    case 'uploading': return 'mdi-upload'
    default: return 'mdi-clock-outline'
  }
}
</script>
