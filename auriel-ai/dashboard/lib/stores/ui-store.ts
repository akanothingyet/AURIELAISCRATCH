"use client"

import { create } from "zustand"

// State management for UI interactions and preferences
interface UIState {
  sidebarOpen: boolean
  theme: "light" | "dark" | "system"
  notifications: any[]
  loading: { [key: string]: boolean }
  
  // Actions
  toggleSidebar: () => void
  setTheme: (theme: "light" | "dark" | "system") => void
  addNotification: (notification: any) => void
  removeNotification: (id: string) => void
  setLoading: (key: string, loading: boolean) => void
}

export const useUIStore = create<UIState>((set, get) => ({
  sidebarOpen: true,
  theme: "dark", // Default dark theme for elite dashboard
  notifications: [],
  loading: {},
  
  toggleSidebar: () => {
    // Toggle dashboard sidebar visibility
    set({ sidebarOpen: !get().sidebarOpen })
  },
  
  setTheme: (theme: "light" | "dark" | "system") => {
    // Set dashboard theme preference
    set({ theme })
    
    // Apply theme to document
    if (typeof document !== "undefined") {
      document.documentElement.classList.remove("light", "dark")
      if (theme !== "system") {
        document.documentElement.classList.add(theme)
      }
    }
  },
  
  addNotification: (notification: any) => {
    // Add system notification (processing updates, errors, etc.)
    const notifications = [...get().notifications, { 
      ...notification, 
      id: Date.now().toString(),
      timestamp: new Date()
    }]
    set({ notifications })
  },
  
  removeNotification: (id: string) => {
    // Remove notification from queue
    const notifications = get().notifications.filter(n => n.id !== id)
    set({ notifications })
  },
  
  setLoading: (key: string, loading: boolean) => {
    // Set loading state for specific UI components
    const loadingState = { ...get().loading, [key]: loading }
    set({ loading: loadingState })
  }
}))