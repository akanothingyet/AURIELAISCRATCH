import React from "react"

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <div className="dashboard-layout">
      {/* AurielAI Elite Dashboard Layout */}
      {/* Manages navigation and layout for all dashboard pages */}
      <nav className="dashboard-nav">
        {/* Navigation for Projects, Processing, Services, Analytics, Queue, Settings */}
      </nav>
      <main className="dashboard-main">
        {children}
      </main>
    </div>
  )
}