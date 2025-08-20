"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface CheckboxProps {
  children?: React.ReactNode
  className?: string
}

export function Checkbox({ children, className }: CheckboxProps) {
  return (
    <div className={cn("checkbox", className)}>
      {/* Checkbox implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}