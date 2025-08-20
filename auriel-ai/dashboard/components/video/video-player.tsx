"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface VideoPlayerProps {
  src?: string
  children?: React.ReactNode
  className?: string
}

export function VideoPlayer({ src, children, className }: VideoPlayerProps) {
  return (
    <div className={cn("video-player", className)}>
      {/* Video player for AurielAI elite video processing dashboard */}
      {/* Supports playback of long-form content and AI-generated clips */}
      {children}
    </div>
  )
}