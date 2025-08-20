"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface ProgressProps {
  children?: React.ReactNode
  className?: string
}

export function Progress({ children, className }: ProgressProps) {
  return (
    <div className={cn("progress", className)}>
      {/* Progress implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}