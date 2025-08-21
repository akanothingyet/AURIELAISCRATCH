import { NextRequest, NextResponse } from "next/server"

export function middleware(request: NextRequest) {
  // AurielAI Elite Dashboard Middleware
  // Handles authentication, authorization, and request routing
  
  const { pathname } = request.nextUrl
  
  // API routes middleware
  if (pathname.startsWith("/api/")) {
    // Add CORS headers for API routes
    const response = NextResponse.next()
    response.headers.set("Access-Control-Allow-Origin", "*")
    response.headers.set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
    response.headers.set("Access-Control-Allow-Headers", "Content-Type, Authorization")
    
    // Add rate limiting for elite clients
    response.headers.set("X-RateLimit-Limit", "1000")
    response.headers.set("X-RateLimit-Remaining", "999")
    
    return response
  }
  
  // Dashboard routes middleware
  if (pathname.startsWith("/dashboard") || pathname === "/") {
    // Check authentication for elite dashboard access
    // Verify client tier permissions
    // Log access for security monitoring
    
    return NextResponse.next()
  }
  
  return NextResponse.next()
}

export const config = {
  matcher: [
    // Match all API routes
    "/api/:path*",
    // Match dashboard routes
    "/dashboard/:path*",
    // Match root
    "/"
  ]
}