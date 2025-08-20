"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface MetricsDashboardProps {
  metrics?: any[]
  children?: React.ReactNode
  className?: string
}

export function MetricsDashboard({ metrics, children, className }: MetricsDashboardProps) {
  return (
    <div className={cn("metrics-dashboard", className)}>
      {/* Comprehensive metrics dashboard for AurielAI */}
      {/* Aggregates data from all 50+ AI systems */}
      {children}
    </div>
  )
}