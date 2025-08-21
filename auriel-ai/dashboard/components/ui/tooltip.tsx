"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface TooltipProps {
  children?: React.ReactNode
  className?: string
}

export function Tooltip({ children, className }: TooltipProps) {
  return (
    <div className={cn("tooltip", className)}>
      {/* Tooltip implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}