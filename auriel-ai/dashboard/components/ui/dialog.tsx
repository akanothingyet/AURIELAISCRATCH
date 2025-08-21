"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface DialogProps {
  children?: React.ReactNode
  className?: string
}

export function Dialog({ children, className }: DialogProps) {
  return (
    <div className={cn("dialog", className)}>
      {/* Dialog implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}