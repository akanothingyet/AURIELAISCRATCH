"use client"

import { create } from "zustand"

// State management for Redis processing queue
interface QueueState {
  queue: any[]
  processing: any[]
  completed: any[]
  failed: any[]
  loading: boolean
  error: string | null
  
  // Actions
  fetchQueueStatus: () => Promise<void>
  addToQueue: (item: any) => void
  updateQueueItem: (itemId: string, status: string) => void
  removeFromQueue: (itemId: string) => void
}

export const useQueueStore = create<QueueState>((set, get) => ({
  queue: [],
  processing: [],
  completed: [],
  failed: [],
  loading: false,
  error: null,
  
  fetchQueueStatus: async () => {
    // Fetch Redis queue status for video processing
    // Monitor backlog, priorities, and processing times
    set({ loading: true, error: null })
    
    try {
      // API call to fetch queue status
      set({ loading: false })
    } catch (error) {
      set({ loading: false, error: "Failed to fetch queue status" })
    }
  },
  
  addToQueue: (item: any) => {
    // Add new video processing job to queue
    const queue = [...get().queue, item]
    set({ queue })
  },
  
  updateQueueItem: (itemId: string, status: string) => {
    // Update queue item status (processing, completed, failed)
    // Move between different status arrays
    const state = get()
    
    // Find and remove item from current location
    let item: any = null
    const queue = state.queue.filter(i => {
      if (i.id === itemId) { item = { ...i, status }; return false }
      return true
    })
    
    // Add to appropriate status array
    if (status === "processing") {
      set({ queue, processing: [...state.processing, item] })
    } else if (status === "completed") {
      set({ processing: state.processing.filter(i => i.id !== itemId), completed: [...state.completed, item] })
    } else if (status === "failed") {
      set({ processing: state.processing.filter(i => i.id !== itemId), failed: [...state.failed, item] })
    }
  },
  
  removeFromQueue: (itemId: string) => {
    // Remove item from queue entirely
    const state = get()
    set({
      queue: state.queue.filter(i => i.id !== itemId),
      processing: state.processing.filter(i => i.id !== itemId),
      completed: state.completed.filter(i => i.id !== itemId),
      failed: state.failed.filter(i => i.id !== itemId)
    })
  }
}))