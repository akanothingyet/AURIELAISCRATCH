"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface SelectProps {
  children?: React.ReactNode
  className?: string
}

export function Select({ children, className }: SelectProps) {
  return (
    <div className={cn("select", className)}>
      {/* Select implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}