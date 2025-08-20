"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface ScrollAreaProps {
  children?: React.ReactNode
  className?: string
}

export function ScrollArea({ children, className }: ScrollAreaProps) {
  return (
    <div className={cn("scroll-area", className)}>
      {/* ScrollArea implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}