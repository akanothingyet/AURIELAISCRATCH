"use client"

// WebSocket client for real-time AurielAI dashboard updates
class AurielWebSocket {
  private ws: WebSocket | null = null
  private url: string
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectTimeout: NodeJS.Timeout | null = null
  private eventHandlers: Map<string, Set<Function>> = new Map()

  constructor(url: string = "ws://localhost:3000/api/ws") {
    this.url = url
  }

  connect() {
    // Connect to WebSocket for real-time updates
    if (typeof window === "undefined") return // Server-side safety

    try {
      this.ws = new WebSocket(this.url)
      
      this.ws.onopen = () => {
        console.log("AurielAI WebSocket connected")
        this.reconnectAttempts = 0
        this.emit("connected", null)
      }
      
      this.ws.onmessage = (event) => {
        // Handle real-time updates from AurielAI services
        try {
          const data = JSON.parse(event.data)
          this.emit(data.type, data.payload)
        } catch (error) {
          console.error("Failed to parse WebSocket message:", error)
        }
      }
      
      this.ws.onclose = () => {
        console.log("AurielAI WebSocket disconnected")
        this.emit("disconnected", null)
        this.attemptReconnect()
      }
      
      this.ws.onerror = (error) => {
        console.error("AurielAI WebSocket error:", error)
        this.emit("error", error)
      }
    } catch (error) {
      console.error("Failed to connect WebSocket:", error)
    }
  }

  disconnect() {
    // Disconnect WebSocket
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout)
    }
    
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  private attemptReconnect() {
    // Automatic reconnection for critical dashboard updates
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error("Max reconnection attempts reached")
      return
    }

    this.reconnectAttempts++
    const delay = Math.pow(2, this.reconnectAttempts) * 1000 // Exponential backoff

    console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`)
    
    this.reconnectTimeout = setTimeout(() => {
      this.connect()
    }, delay)
  }

  on(event: string, handler: Function) {
    // Subscribe to WebSocket events
    if (!this.eventHandlers.has(event)) {
      this.eventHandlers.set(event, new Set())
    }
    this.eventHandlers.get(event)!.add(handler)
  }

  off(event: string, handler: Function) {
    // Unsubscribe from WebSocket events
    const handlers = this.eventHandlers.get(event)
    if (handlers) {
      handlers.delete(handler)
    }
  }

  private emit(event: string, data: any) {
    // Emit events to registered handlers
    const handlers = this.eventHandlers.get(event)
    if (handlers) {
      handlers.forEach(handler => {
        try {
          handler(data)
        } catch (error) {
          console.error(`Error in WebSocket event handler for ${event}:`, error)
        }
      })
    }
  }

  send(message: any) {
    // Send message to WebSocket server
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message))
    } else {
      console.warn("WebSocket not connected, cannot send message")
    }
  }
}

// Singleton instance for the dashboard
export const aurielWS = new AurielWebSocket()

// Hook for React components to use WebSocket
export function useWebSocket() {
  return {
    connect: () => aurielWS.connect(),
    disconnect: () => aurielWS.disconnect(),
    on: (event: string, handler: Function) => aurielWS.on(event, handler),
    off: (event: string, handler: Function) => aurielWS.off(event, handler),
    send: (message: any) => aurielWS.send(message)
  }
}