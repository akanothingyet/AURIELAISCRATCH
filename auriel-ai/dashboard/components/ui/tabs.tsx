"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface TabsProps {
  children?: React.ReactNode
  className?: string
}

export function Tabs({ children, className }: TabsProps) {
  return (
    <div className={cn("tabs", className)}>
      {/* Tabs implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}