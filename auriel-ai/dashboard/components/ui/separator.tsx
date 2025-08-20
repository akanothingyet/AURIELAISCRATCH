"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface SeparatorProps {
  children?: React.ReactNode
  className?: string
}

export function Separator({ children, className }: SeparatorProps) {
  return (
    <div className={cn("separator", className)}>
      {/* Separator implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}