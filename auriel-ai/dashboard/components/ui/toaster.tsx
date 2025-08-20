"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface ToasterProps {
  children?: React.ReactNode
  className?: string
}

export function Toaster({ children, className }: ToasterProps) {
  return (
    <div className={cn("toaster", className)}>
      {/* Toaster implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}