"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface ToastProps {
  children?: React.ReactNode
  className?: string
}

export function Toast({ children, className }: ToastProps) {
  return (
    <div className={cn("toast", className)}>
      {/* Toast implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}