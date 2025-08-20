"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface ManualOverrideProps {
  onOverride?: () => void
  children?: React.ReactNode
  className?: string
}

export function ManualOverride({ onOverride, children, className }: ManualOverrideProps) {
  return (
    <div className={cn("manual-override", className)}>
      {/* Manual override controls for elite operators */}
      {/* Allows bypassing AI decisions for custom editing */}
      {children}
    </div>
  )
}