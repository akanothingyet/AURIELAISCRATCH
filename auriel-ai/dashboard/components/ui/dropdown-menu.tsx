"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface DropdownMenuProps {
  children?: React.ReactNode
  className?: string
}

export function DropdownMenu({ children, className }: DropdownMenuProps) {
  return (
    <div className={cn("dropdown-menu", className)}>
      {/* DropdownMenu implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}