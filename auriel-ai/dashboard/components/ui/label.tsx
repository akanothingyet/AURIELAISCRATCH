"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface LabelProps {
  children?: React.ReactNode
  className?: string
}

export function Label({ children, className }: LabelProps) {
  return (
    <div className={cn("label", className)}>
      {/* Label implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}