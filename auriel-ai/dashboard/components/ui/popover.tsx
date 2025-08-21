"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface PopoverProps {
  children?: React.ReactNode
  className?: string
}

export function Popover({ children, className }: PopoverProps) {
  return (
    <div className={cn("popover", className)}>
      {/* Popover implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}