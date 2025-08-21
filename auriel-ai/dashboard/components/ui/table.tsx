"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface TableProps {
  children?: React.ReactNode
  className?: string
}

export function Table({ children, className }: TableProps) {
  return (
    <div className={cn("table", className)}>
      {/* Table implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}