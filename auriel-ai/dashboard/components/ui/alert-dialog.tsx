"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface AlertDialogProps {
  children?: React.ReactNode
  className?: string
}

export function AlertDialog({ children, className }: AlertDialogProps) {
  return (
    <div className={cn("alert-dialog", className)}>
      {/* AlertDialog implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}