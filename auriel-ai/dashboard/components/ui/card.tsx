"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface CardProps {
  children?: React.ReactNode
  className?: string
}

export function Card({ children, className }: CardProps) {
  return (
    <div className={cn("card", className)}>
      {/* Card implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}