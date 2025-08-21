"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface TextareaProps {
  children?: React.ReactNode
  className?: string
}

export function Textarea({ children, className }: TextareaProps) {
  return (
    <div className={cn("textarea", className)}>
      {/* Textarea implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}