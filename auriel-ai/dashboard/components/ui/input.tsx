"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface InputProps {
  children?: React.ReactNode
  className?: string
}

export function Input({ children, className }: InputProps) {
  return (
    <div className={cn("input", className)}>
      {/* Input implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}