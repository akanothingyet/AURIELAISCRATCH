"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface BadgeProps {
  children?: React.ReactNode
  className?: string
}

export function Badge({ children, className }: BadgeProps) {
  return (
    <div className={cn("badge", className)}>
      {/* Badge implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}