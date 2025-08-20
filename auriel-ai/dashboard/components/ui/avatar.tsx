"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface AvatarProps {
  children?: React.ReactNode
  className?: string
}

export function Avatar({ children, className }: AvatarProps) {
  return (
    <div className={cn("avatar", className)}>
      {/* Avatar implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}