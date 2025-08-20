"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface QueueStatusProps {
  queueData?: any[]
  children?: React.ReactNode
  className?: string
}

export function QueueStatus({ queueData, children, className }: QueueStatusProps) {
  return (
    <div className={cn("queue-status", className)}>
      {/* Redis queue status for video processing pipeline */}
      {/* Shows backlog and processing priorities */}
      {children}
    </div>
  )
}