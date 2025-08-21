"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface ServiceRestartProps {
  onRestart?: (serviceId: string) => void
  children?: React.ReactNode
  className?: string
}

export function ServiceRestart({ onRestart, children, className }: ServiceRestartProps) {
  return (
    <div className={cn("service-restart", className)}>
      {/* Service restart controls for Docker containers */}
      {/* Manages individual AI service lifecycle */}
      {children}
    </div>
  )
}