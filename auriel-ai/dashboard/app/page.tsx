/**
 * AurielAI Dashboard Home Page
 * 
 * Elite client landing page with overview of video processing capabilities.
 * Features real-time metrics, recent projects, and quick actions.
 */

import { Metadata } from 'next'
import { DashboardShell } from '@/components/dashboard/shell'
import { DashboardHeader } from '@/components/dashboard/header'
import { MetricsOverview } from '@/components/dashboard/metrics-overview'
import { RecentProjects } from '@/components/dashboard/recent-projects'
import { QuickActions } from '@/components/dashboard/quick-actions'
import { SystemStatus } from '@/components/dashboard/system-status'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export const metadata: Metadata = {
  title: 'Dashboard - AurielAI',
  description: 'Elite video content transformation dashboard',
}

export default function DashboardPage() {
  return (
    <DashboardShell>
      <DashboardHeader
        heading="Elite Content Dashboard"
        text="Transform your long-form content into viral short-form videos using 50+ AI systems."
      />
      
      <div className="grid gap-6">
        {/* System Status Banner */}
        <SystemStatus />
        
        {/* Metrics Overview */}
        <MetricsOverview />
        
        {/* Main Content Grid */}
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {/* Quick Actions */}
          <Card className="lg:col-span-1">
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
              <CardDescription>
                Start your next video transformation
              </CardDescription>
            </CardHeader>
            <CardContent>
              <QuickActions />
            </CardContent>
          </Card>
          
          {/* Recent Projects */}
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>Recent Projects</CardTitle>
              <CardDescription>
                Your latest video transformations
              </CardDescription>
            </CardHeader>
            <CardContent>
              <RecentProjects />
            </CardContent>
          </Card>
        </div>
        
        {/* AI Services Status */}
        <Card>
          <CardHeader>
            <CardTitle>AI Services Performance</CardTitle>
            <CardDescription>
              Real-time status of 50+ specialized AI systems
            </CardDescription>
          </CardHeader>
          <CardContent>
            {/* TODO: Implement AI services status grid */}
            <div className="text-muted-foreground">
              AI services monitoring dashboard coming soon...
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardShell>
  )
}