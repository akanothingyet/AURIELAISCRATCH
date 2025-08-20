/**
 * AurielAI Dashboard Utilities
 * Common utility functions for the elite video transformation dashboard
 */

import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

/**
 * Combine class names using clsx and tailwind-merge
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/**
 * Format file size in human readable format
 */
export function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 Bytes'
  
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * Format duration in human readable format
 */
export function formatDuration(seconds: number): string {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = Math.floor(seconds % 60)
  
  if (hours > 0) {
    return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  }
  return `${minutes}:${secs.toString().padStart(2, '0')}`
}

/**
 * Format processing status for display
 */
export function formatProcessingStatus(status: string): string {
  return status
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

/**
 * Get status color for UI elements
 */
export function getStatusColor(status: string): string {
  switch (status.toLowerCase()) {
    case 'completed':
    case 'success':
      return 'text-green-600 bg-green-50'
    case 'processing':
    case 'in_progress':
      return 'text-blue-600 bg-blue-50'
    case 'failed':
    case 'error':
      return 'text-red-600 bg-red-50'
    case 'queued':
    case 'pending':
      return 'text-yellow-600 bg-yellow-50'
    default:
      return 'text-gray-600 bg-gray-50'
  }
}

/**
 * Calculate processing progress percentage
 */
export function calculateProgress(completed: number, total: number): number {
  if (total === 0) return 0
  return Math.round((completed / total) * 100)
}

/**
 * Debounce function for search inputs
 */
export function debounce<T extends (...args: any[]) => any>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout
  return (...args: Parameters<T>) => {
    clearTimeout(timeout)
    timeout = setTimeout(() => func(...args), wait)
  }
}

/**
 * Validate video file type
 */
export function isValidVideoFile(file: File): boolean {
  const validTypes = [
    'video/mp4',
    'video/avi',
    'video/mov',
    'video/quicktime',
    'video/x-msvideo',
    'video/webm'
  ]
  return validTypes.includes(file.type)
}

/**
 * Generate unique ID for tracking
 */
export function generateId(): string {
  return Math.random().toString(36).substring(2, 15) + 
         Math.random().toString(36).substring(2, 15)
}

/**
 * Format API error messages
 */
export function formatApiError(error: any): string {
  if (error.response?.data?.message) {
    return error.response.data.message
  }
  if (error.message) {
    return error.message
  }
  return 'An unexpected error occurred'
}

/**
 * Elite client tier colors and badges
 */
export function getClientTierStyle(tier: string): string {
  switch (tier.toLowerCase()) {
    case 'elite':
      return 'bg-gradient-to-r from-purple-500 to-pink-500 text-white'
    case 'premium':
      return 'bg-gradient-to-r from-blue-500 to-indigo-500 text-white'
    case 'standard':
      return 'bg-gray-500 text-white'
    default:
      return 'bg-gray-300 text-gray-700'
  }
}

/**
 * Platform-specific styling
 */
export function getPlatformStyle(platform: string): string {
  switch (platform.toLowerCase()) {
    case 'tiktok':
      return 'bg-black text-white'
    case 'youtube':
      return 'bg-red-600 text-white'
    case 'instagram':
      return 'bg-gradient-to-r from-purple-500 to-pink-500 text-white'
    case 'twitter':
      return 'bg-blue-400 text-white'
    default:
      return 'bg-gray-500 text-white'
  }
}