"use client"

import * * React from "react"
import { cn } from "@/lib/utils"

export interface PreviewGridProps {
  previews?: any[]
  children?: React.ReactNode
  className?: string
}

export function PreviewGrid({ previews, children, className }: PreviewGridProps) {
  return (
    <div className={cn("preview-grid", className)}>
      {/* Preview grid for AurielAI generated content */}
      {/* Shows thumbnails and preview clips for elite clients */}
      {children}
    </div>
  )
}