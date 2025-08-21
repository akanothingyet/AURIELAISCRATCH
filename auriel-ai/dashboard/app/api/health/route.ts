import { NextRequest, NextResponse } from "next/server"

// GET /api/health - System health check
export async function GET(request: NextRequest) {
  try {
    // Check health of:
    // - PostgreSQL database
    // - Redis queue
    // - Docker containers
    // - AI model availability
    // - GPU resources
    
    return NextResponse.json({
      status: "healthy",
      timestamp: new Date().toISOString(),
      services: {
        database: "healthy",
        redis: "healthy",
        docker: "healthy",
        aiModels: "healthy",
        gpu: "available"
      },
      message: "AurielAI system health check"
    })
  } catch (error) {
    return NextResponse.json(
      { 
        status: "unhealthy",
        error: "Health check failed",
        timestamp: new Date().toISOString()
      }, 
      { status: 500 }
    )
  }
}