"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface EmergencyStopProps {
  onEmergencyStop?: () => void
  children?: React.ReactNode
  className?: string
}

export function EmergencyStop({ onEmergencyStop, children, className }: EmergencyStopProps) {
  return (
    <div className={cn("emergency-stop", className)}>
      {/* Emergency stop for all processing pipelines */}
      {/* Critical control for system-wide halt */}
      {children}
    </div>
  )
}