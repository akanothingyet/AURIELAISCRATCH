"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface NavigationMenuProps {
  children?: React.ReactNode
  className?: string
}

export function NavigationMenu({ children, className }: NavigationMenuProps) {
  return (
    <div className={cn("navigation-menu", className)}>
      {/* NavigationMenu implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}