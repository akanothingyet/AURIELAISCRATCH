"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface CommandProps {
  children?: React.ReactNode
  className?: string
}

export function Command({ children, className }: CommandProps) {
  return (
    <div className={cn("command", className)}>
      {/* Command implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}