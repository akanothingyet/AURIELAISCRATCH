"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface SheetProps {
  children?: React.ReactNode
  className?: string
}

export function Sheet({ children, className }: SheetProps) {
  return (
    <div className={cn("sheet", className)}>
      {/* Sheet implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}