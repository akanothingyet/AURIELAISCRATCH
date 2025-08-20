"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface AccordionProps {
  children?: React.ReactNode
  className?: string
}

export function Accordion({ children, className }: AccordionProps) {
  return (
    <div className={cn("accordion", className)}>
      {/* Accordion implementation for AurielAI dashboard */}
      {children}
    </div>
  )
}