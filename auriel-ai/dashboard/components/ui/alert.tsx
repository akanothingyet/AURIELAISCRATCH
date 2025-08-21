"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface AlertProps {
  children?: React.ReactNode
  className?: string
}

export function Alert({ children, className }: AlertProps) {
  return (
    <div className={cn("alert", className)}>
      {/* Alert implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}