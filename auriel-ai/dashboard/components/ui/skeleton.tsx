"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface SkeletonProps {
  children?: React.ReactNode
  className?: string
}

export function Skeleton({ children, className }: SkeletonProps) {
  return (
    <div className={cn("skeleton", className)}>
      {/* Skeleton implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}