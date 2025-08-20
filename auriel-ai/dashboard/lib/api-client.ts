/**
 * AurielAI API Client
 * Elite video transformation API client with retry logic and error handling
 */

import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'

export interface VideoProcessingRequest {
  videoPath: string
  platform: 'tiktok' | 'youtube' | 'instagram' | 'twitter'
  style: string
  duration?: number
  quality: 'standard' | 'premium' | 'elite'
}

export interface VideoProcessingResponse {
  jobId: string
  status: 'queued' | 'processing' | 'completed' | 'failed'
  progress: number
  estimatedCompletion: string
  results?: {
    videoUrl: string
    thumbnailUrl: string
    title: string
    description: string
    hashtags: string[]
    analytics: any
  }
}

export interface ServiceHealthResponse {
  status: 'healthy' | 'unhealthy'
  service: string
  uptime: number
  lastCheck: string
}

class AurielAPIClient {
  private client: AxiosInstance

  constructor(baseURL?: string) {
    this.client = axios.create({
      baseURL: baseURL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor for auth
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      async (error) => {
        if (error.response?.status === 401) {
          // Handle unauthorized - redirect to login
          localStorage.removeItem('auth_token')
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  // Video Processing
  async processVideo(request: VideoProcessingRequest): Promise<VideoProcessingResponse> {
    const response = await this.client.post('/api/videos/process', request)
    return response.data
  }

  async getProcessingStatus(jobId: string): Promise<VideoProcessingResponse> {
    const response = await this.client.get(`/api/videos/status/${jobId}`)
    return response.data
  }

  async getProcessingHistory(limit = 20): Promise<VideoProcessingResponse[]> {
    const response = await this.client.get(`/api/videos/history?limit=${limit}`)
    return response.data
  }

  // Service Health
  async getServiceHealth(): Promise<Record<string, ServiceHealthResponse>> {
    const response = await this.client.get('/api/health/services')
    return response.data
  }

  async getSystemMetrics(): Promise<any> {
    const response = await this.client.get('/api/metrics/system')
    return response.data
  }

  // Analytics
  async getAnalytics(period = '24h'): Promise<any> {
    const response = await this.client.get(`/api/analytics?period=${period}`)
    return response.data
  }

  async getPerformanceMetrics(): Promise<any> {
    const response = await this.client.get('/api/metrics/performance')
    return response.data
  }

  // Client Management (Elite)
  async getClientProfile(): Promise<any> {
    const response = await this.client.get('/api/client/profile')
    return response.data
  }

  async updateClientPreferences(preferences: any): Promise<any> {
    const response = await this.client.put('/api/client/preferences', preferences)
    return response.data
  }

  // File Upload
  async uploadVideo(file: File, onProgress?: (progress: number) => void): Promise<string> {
    const formData = new FormData()
    formData.append('video', file)

    const config: AxiosRequestConfig = {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onProgress(progress)
        }
      },
    }

    const response = await this.client.post('/api/upload', formData, config)
    return response.data.path
  }

  // AI Service Direct Access (for debugging)
  async callAnalysisService(service: string, data: any): Promise<any> {
    const response = await this.client.post(`/api/services/analysis/${service}`, data)
    return response.data
  }

  async callAudioService(service: string, data: any): Promise<any> {
    const response = await this.client.post(`/api/services/audio/${service}`, data)
    return response.data
  }

  async callGenerationService(service: string, data: any): Promise<any> {
    const response = await this.client.post(`/api/services/generation/${service}`, data)
    return response.data
  }

  // Utility methods
  async retry<T>(
    operation: () => Promise<T>,
    maxRetries = 3,
    delay = 1000
  ): Promise<T> {
    let lastError: Error

    for (let i = 0; i <= maxRetries; i++) {
      try {
        return await operation()
      } catch (error) {
        lastError = error as Error
        if (i < maxRetries) {
          await this.sleep(delay * Math.pow(2, i)) // Exponential backoff
        }
      }
    }

    throw lastError!
  }

  private sleep(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms))
  }
}

// Export singleton instance
export const apiClient = new AurielAPIClient()
export default AurielAPIClient